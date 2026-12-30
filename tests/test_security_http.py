"""Synthetic HTTP transports only; these tests never inspect a real Site."""
from email.message import Message
import json
import multiprocessing
import socket
import ssl
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, HTTPSHandler, build_opener

from scripts.security_http import (
    MAX_REQUESTS, MAX_RESPONSE_BYTES, REASON_CODES, REQUEST_TIMEOUT,
    _make_opener, _observe_site, _observe_with_deadline, observe_site,
)


ORIGIN = "https://audit.example.invalid"
PRIVATE_MARKER = "invented-private-marker"


def stalled_request_worker(connection, origin, paths, token):
    """Actual collector path: prior finding followed by a stalled synthetic open."""
    class StalledTransport(Transport):
        def open(self, request, timeout):
            if not self.responses:
                threading.Event().wait()
            return super().open(request, timeout)

    transport = StalledTransport(Response(response_headers=headers(
        cookies=(session_cookie(attributes="; Secure; HttpOnly; SameSite=Lax"),),
        complete=False, extra=(("X-Content-Type-Options", "invalid"),))))
    _observe_site(origin, ("/", "/known"), token=token, opener=transport,
                  progress=lambda checkpoint: connection.send(("started", time.monotonic(), checkpoint)))


def stalled_open_worker(connection, origin, paths, token):
    class StalledTransport:
        def open(self, request, timeout):
            threading.Event().wait()

    _observe_site(origin, paths, token=token, opener=StalledTransport(),
                  progress=lambda checkpoint: connection.send(("started", time.monotonic(), checkpoint)))


def stalled_body_worker(connection, origin, paths, token):
    class StalledResponse(Response):
        def read(self, size):
            threading.Event().wait()

    _observe_site(origin, paths, token=token, opener=Transport(StalledResponse()),
                  progress=lambda checkpoint: connection.send(("started", time.monotonic(), checkpoint)))


def stalled_before_open_worker(connection, origin, paths, token):
    """An unresponsive child cannot extend its initial deadline."""
    threading.Event().wait()


def successful_worker(connection, origin, paths, token):
    result = {"https": "pass", "security_headers": "pass", "cookie_attributes": "unverified",
              "request_count": 1, "reason_code": "partial_observation", "checked_at": "2026-01-01T00:00:00Z"}
    connection.send(("started", time.monotonic(), result))
    connection.send(("done", result))
    connection.close()


def headers(*, cookies=(), extra=(), complete=True):
    result = Message()
    if complete:
        result["X-Content-Type-Options"] = "nosniff"
        result["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        result["Referrer-Policy"] = "strict-origin-when-cross-origin"
    for value in cookies:
        result["Set-Cookie"] = value
    for key, value in extra:
        result[key] = value
    return result


def session_cookie(**kwargs):
    fields = {"name": "session", "value": PRIVATE_MARKER, "attributes": "; Secure; HttpOnly; SameSite=Lax"}
    fields.update(kwargs)
    return fields["name"] + "=" + fields["value"] + fields["attributes"]


class Response:
    def __init__(self, url=ORIGIN + "/", *, status=200, response_headers=None, body=b"invented body"):
        self.status = status
        self.headers = response_headers if response_headers is not None else headers(cookies=(session_cookie(),))
        self.url = url
        self.body = body
        self.read_sizes = []
        self.closed = False

    def geturl(self):
        return self.url

    def read(self, size):
        self.read_sizes.append(size)
        return self.body[:size]

    def close(self):
        self.closed = True


class Transport:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))
        if not self.responses:
            raise AssertionError("synthetic response budget exhausted")
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class SecurityHttpTests(unittest.TestCase):
    def assert_sanitized(self, result):
        self.assertEqual(set(result), {"https", "security_headers", "cookie_attributes",
                                      "request_count", "reason_code", "checked_at"})
        self.assertIn(result["reason_code"], REASON_CODES)
        for key in ("https", "security_headers", "cookie_attributes"):
            self.assertIn(result[key], {"pass", "fail", "unverified"})
        self.assertIs(type(result["request_count"]), int)
        self.assertLessEqual(result["request_count"], MAX_REQUESTS)
        self.assertRegex(result["checked_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
        text = json.dumps(result)
        self.assertNotIn(ORIGIN, text)
        self.assertNotIn(PRIVATE_MARKER, text)
        self.assertNotIn("Bearer", text)

    def test_scoped_observations_and_transport_bounds(self):
        response = Response()
        transport = Transport(response)
        result = observe_site(ORIGIN, token=PRIVATE_MARKER, opener=transport)
        self.assertEqual(result["https"], "pass")
        self.assertEqual(result["security_headers"], "pass")
        self.assertEqual(result["cookie_attributes"], "pass")
        self.assertEqual(result["reason_code"], "observed")
        self.assertEqual(result["request_count"], 1)
        request, timeout = transport.requests[0]
        self.assertEqual(timeout, REQUEST_TIMEOUT)
        self.assertEqual(request.get_method(), "GET")
        self.assertIsNone(request.data)
        self.assertEqual(request.get_header("Oai-sites-authorization"), "Bearer " + PRIVATE_MARKER)
        self.assertEqual(response.read_sizes, [MAX_RESPONSE_BYTES + 1])
        self.assertTrue(response.closed)
        self.assert_sanitized(result)

    def test_invalid_targets_make_no_requests_and_reveal_no_values(self):
        targets = ["http://audit.example.invalid", "https://person:password@example.com",
                   ORIGIN + "/private", ORIGIN + "?key=" + PRIVATE_MARKER, ORIGIN + "#fragment",
                   ORIGIN + ":444", "https://audit.example.invalid:bad", "https://audit.example.invalid.",
                   ORIGIN + ":", ORIGIN + "?", ORIGIN + "#",
                   "https://audit.example.invalid\\other.invalid", "https://bad_host.invalid",
                   "https://audit.example.invalid\n", None, 7]
        for target in targets:
            with self.subTest(target_type=type(target).__name__):
                transport = Transport()
                result = observe_site(target, opener=transport)
                self.assertEqual(result["reason_code"], "invalid_target")
                self.assertEqual(result["request_count"], 0)
                self.assertEqual(transport.requests, [])
                self.assert_sanitized(result)
        self.assertEqual(observe_site("http://audit.example.invalid", opener=Transport())["https"], "fail")

    def test_explicit_default_port_and_trailing_slash_are_normalized(self):
        transport = Transport(Response())
        self.assertEqual(observe_site(ORIGIN + ":443/", opener=transport)["https"], "pass")
        self.assertEqual(transport.requests[0][0].full_url, ORIGIN + "/")

    def test_invalid_or_excessive_paths_make_no_requests(self):
        for paths in (("/../private",), ("//other.invalid",), ("/%2e%2e/private",),
                      ("/safe?key=value",), ("/safe#frag",), ("/safe\\bad",), ("/./safe",),
                      ("/safe\n",), ("/space here",), (), "/", (None,), tuple("/" + str(i) for i in range(6))):
            with self.subTest(path_type=type(paths).__name__):
                transport = Transport()
                result = observe_site(ORIGIN, paths, opener=transport)
                self.assertEqual(result["reason_code"], "invalid_paths")
                self.assertFalse(transport.requests)
                self.assert_sanitized(result)

    def test_invalid_credentials_never_reach_transport(self):
        for token in ("", "Bearer has spaces", PRIVATE_MARKER + "\r\nX-Test: value", 3, "x" * 8193):
            transport = Transport()
            result = observe_site(ORIGIN, token=token, opener=transport)
            self.assertEqual(result["reason_code"], "invalid_credential")
            self.assertFalse(transport.requests)
            self.assert_sanitized(result)

    def test_external_downgrade_and_unlisted_redirects_stop_before_forwarding(self):
        locations = ["https://other.example.invalid/", "http://audit.example.invalid/",
                     "//other.example.invalid/", "/unlisted", "/?token=" + PRIVATE_MARKER,
                     "https://user:pass@example.com/", "/%2e%2e/private"]
        locations.extend(["/?", "/#"])
        for location in locations:
            with self.subTest(location_type="invented"):
                response = Response(status=302, response_headers=headers(extra=(("Location", location),)))
                transport = Transport(response)
                result = observe_site(ORIGIN, token=PRIVATE_MARKER, opener=transport)
                self.assertEqual(result["reason_code"], "redirect_blocked")
                self.assertEqual(len(transport.requests), 1)
                self.assertTrue(response.closed)
                self.assert_sanitized(result)

    def test_only_explicit_same_origin_redirect_path_receives_token(self):
        first = Response(status=302, response_headers=headers(cookies=(session_cookie(),),
                                                            extra=(("Location", "/known"),)))
        last = Response(ORIGIN + "/known")
        transport = Transport(first, last)
        result = observe_site(ORIGIN, ("/", "/known"), token=PRIVATE_MARKER, opener=transport)
        self.assertEqual(result["request_count"], 2)
        self.assertEqual(result["reason_code"], "observed")
        self.assertEqual([x[0].full_url for x in transport.requests], [ORIGIN + "/", ORIGIN + "/known"])
        for request, _ in transport.requests:
            self.assertEqual(request.get_header("Oai-sites-authorization"), "Bearer " + PRIVATE_MARKER)
        self.assert_sanitized(result)

    def test_redirect_cycle_stops_at_total_request_budget(self):
        transport = Transport(*(Response(status=302, response_headers=headers(extra=(("Location", "/"),)))
                                for _ in range(MAX_REQUESTS)))
        result = observe_site(ORIGIN, opener=transport)
        self.assertEqual(result["reason_code"], "request_limit")
        self.assertEqual(len(transport.requests), MAX_REQUESTS)
        self.assert_sanitized(result)

    def test_duplicate_paths_do_not_spend_more_requests(self):
        transport = Transport(Response())
        result = observe_site(ORIGIN, ("/", "/"), opener=transport)
        self.assertEqual(result["request_count"], 1)
        self.assert_sanitized(result)

    def test_http_errors_are_observations_not_authentication_passes(self):
        for status in (401, 403, 404, 500):
            with self.subTest(status=status):
                response = Response(status=status)
                result = observe_site(ORIGIN, opener=Transport(response))
                self.assertEqual(result["https"], "pass")
                self.assertEqual(result["reason_code"], "http_error")
                self.assertEqual(result["security_headers"], "unverified")
                self.assertEqual(result["cookie_attributes"], "unverified")
                self.assertTrue(response.closed)
                self.assert_sanitized(result)

    def test_urllib_http_error_redirect_is_handled_without_following(self):
        error_headers = headers(extra=(("Location", "https://other.example.invalid/"),))
        error = HTTPError(ORIGIN + "/", 302, PRIVATE_MARKER, error_headers, None)
        result = observe_site(ORIGIN, token=PRIVATE_MARKER, opener=Transport(error))
        self.assertEqual(result["reason_code"], "redirect_blocked")
        self.assert_sanitized(result)

    def test_timeout_and_network_errors_remain_unverified_and_sanitized(self):
        for error in (TimeoutError(PRIVATE_MARKER), socket.timeout(PRIVATE_MARKER),
                      URLError(PRIVATE_MARKER), RuntimeError(PRIVATE_MARKER)):
            with self.subTest(error_type=type(error).__name__):
                result = observe_site(ORIGIN, opener=Transport(error))
                self.assertEqual(result["reason_code"], "connection_failed")
                self.assertEqual(result["https"], "unverified")
                self.assert_sanitized(result)

    def test_certificate_verification_failure_is_a_scoped_tls_failure(self):
        for error in (ssl.SSLCertVerificationError(PRIVATE_MARKER),
                      URLError(ssl.SSLCertVerificationError(PRIVATE_MARKER))):
            result = observe_site(ORIGIN, opener=Transport(error))
            self.assertEqual(result["https"], "fail")
            self.assertEqual(result["reason_code"], "connection_failed")
            self.assert_sanitized(result)

    def test_response_limit_and_malformed_responses_never_leak_body(self):
        response = Response(body=(PRIVATE_MARKER.encode() * MAX_RESPONSE_BYTES))
        result = observe_site(ORIGIN, opener=Transport(response))
        self.assertEqual(result["reason_code"], "response_too_large")
        self.assertEqual(response.read_sizes, [MAX_RESPONSE_BYTES + 1])
        self.assertTrue(response.closed)
        self.assert_sanitized(result)
        for response in (Response(status="200"), Response(body=PRIVATE_MARKER),
                         Response(response_headers={}), Response(response_headers=headers(
                             extra=(("X-Content-Type-Options", PRIVATE_MARKER + "\n"),)))):
            result = observe_site(ORIGIN, opener=Transport(response))
            self.assertEqual(result["reason_code"], "malformed_response")
            self.assertTrue(response.closed)
            self.assert_sanitized(result)

    def test_transport_cannot_disguise_an_effective_external_response(self):
        result = observe_site(ORIGIN, opener=Transport(Response("https://other.example.invalid/")))
        self.assertEqual(result["reason_code"], "redirect_blocked")
        self.assert_sanitized(result)

    def test_absent_optional_headers_and_cookies_are_not_passing(self):
        result = observe_site(ORIGIN, opener=Transport(Response(response_headers=headers(complete=False))))
        self.assertEqual(result["security_headers"], "unverified")
        self.assertEqual(result["cookie_attributes"], "unverified")
        self.assertEqual(result["reason_code"], "partial_observation")
        self.assert_sanitized(result)

    def test_invalid_nosniff_and_malformed_hsts_are_definite_header_findings(self):
        for key, value in (("X-Content-Type-Options", "invalid"),
                           ("Strict-Transport-Security", "max-age=not-a-number"),
                           ("Strict-Transport-Security", 'max-age="31536000')):
            response_headers = headers()
            del response_headers[key]
            response_headers[key] = value
            result = observe_site(ORIGIN, opener=Transport(Response(response_headers=response_headers)))
            self.assertEqual(result["security_headers"], "fail")
            self.assert_sanitized(result)

    def test_disabled_hsts_and_unrecognized_referrer_policy_are_advisory(self):
        for key, value in (("Strict-Transport-Security", "max-age=0"),
                           ("Referrer-Policy", "unsafe-url")):
            response_headers = headers()
            del response_headers[key]
            response_headers[key] = value
            result = observe_site(ORIGIN, opener=Transport(Response(response_headers=response_headers)))
            self.assertEqual(result["security_headers"], "unverified")
            self.assert_sanitized(result)

    def test_quoted_hsts_and_unknown_extension_do_not_create_false_findings(self):
        response_headers = headers()
        del response_headers["Strict-Transport-Security"]
        response_headers["Strict-Transport-Security"] = 'max-age-extension=1; max-age = "31536000"'
        result = observe_site(ORIGIN, opener=Transport(Response(response_headers=response_headers)))
        self.assertEqual(result["security_headers"], "pass")
        self.assert_sanitized(result)

    def test_each_recognizable_session_cookie_needs_secure_http_only_and_same_site(self):
        for attributes in ("; HttpOnly; SameSite=Lax", "; Secure; SameSite=Lax",
                           "; Secure; HttpOnly", "; Secure; HttpOnly; SameSite=invalid"):
            response_headers = headers(cookies=(session_cookie(attributes=attributes),))
            result = observe_site(ORIGIN, opener=Transport(Response(response_headers=response_headers)))
            self.assertEqual(result["cookie_attributes"], "fail")
            self.assert_sanitized(result)

    def test_cookie_headers_remain_separate_despite_expires_commas(self):
        response_headers = headers(cookies=(
            session_cookie(attributes="; Secure; HttpOnly; SameSite=None; Expires=Wed, 09 Jun 2027 10:18:14 GMT"),
            session_cookie(name="__Secure-authjs.session-token.0"),
            "__cf_bm=" + PRIVATE_MARKER + "; Secure; SameSite=None",
        ))
        result = observe_site(ORIGIN, opener=Transport(Response(response_headers=response_headers)))
        self.assertEqual(result["cookie_attributes"], "pass")
        self.assert_sanitized(result)

    def test_non_session_gateway_or_preference_cookies_are_not_auth_findings(self):
        for cookie in ("__cf_bm=" + PRIVATE_MARKER, "theme=light", "analytics_session_flag=1"):
            result = observe_site(ORIGIN, opener=Transport(Response(response_headers=headers(cookies=(cookie,)))))
            self.assertEqual(result["cookie_attributes"], "unverified")
            self.assert_sanitized(result)

    def test_host_prefix_rules_and_malformed_session_cookie_stay_explicit(self):
        response_headers = headers(cookies=(session_cookie(name="__Host-session", attributes=
                                  "; Secure; HttpOnly; SameSite=Lax; Domain=example.invalid; Path=/"),))
        self.assertEqual(observe_site(ORIGIN, opener=Transport(Response(
            response_headers=response_headers)))["cookie_attributes"], "fail")
        result = observe_site(ORIGIN, opener=Transport(Response(response_headers=headers(
            cookies=('session="unterminated',)))))
        self.assertEqual(result["cookie_attributes"], "unverified")
        self.assert_sanitized(result)

    def test_failed_subcheck_is_preserved_when_a_later_route_cannot_be_observed(self):
        response_headers = headers(cookies=(session_cookie(attributes="; Secure"),))
        result = observe_site(ORIGIN, ("/", "/known"), opener=Transport(
            Response(response_headers=response_headers), TimeoutError(PRIVATE_MARKER)))
        self.assertEqual(result["cookie_attributes"], "fail")
        self.assertEqual(result["reason_code"], "connection_failed")
        self.assert_sanitized(result)

    def test_default_transport_disables_redirects_and_uses_verified_tls(self):
        transport = _make_opener()
        redirect_handlers = [handler for handler in transport.handlers if isinstance(handler, HTTPRedirectHandler)]
        self.assertEqual(len(redirect_handlers), 1)
        self.assertIsNone(redirect_handlers[0].redirect_request(None, None, 302, "", {}, "https://other.invalid/"))
        tls_handlers = [handler for handler in transport.handlers if isinstance(handler, HTTPSHandler)]
        self.assertEqual(len(tls_handlers), 1)
        self.assertEqual(tls_handlers[0]._context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(tls_handlers[0]._context.check_hostname)

    def test_supplied_urllib_transport_with_automatic_redirects_is_rejected(self):
        # Constructing an opener makes no connection. It must be rejected before open.
        result = observe_site(ORIGIN, token=PRIVATE_MARKER, opener=build_opener())
        self.assertEqual(result["request_count"], 0)
        self.assertEqual(result["reason_code"], "invalid_target")
        self.assert_sanitized(result)

    def deadline_initial(self):
        return {"https": "unverified", "security_headers": "unverified", "cookie_attributes": "unverified",
                "request_count": 0, "reason_code": "partial_observation", "checked_at": "2026-01-01T00:00:00Z"}

    def test_hard_deadline_cancels_stalled_request_and_preserves_confirmed_failure(self):
        existing_children = {process.pid for process in multiprocessing.active_children()}
        before = time.monotonic()
        result = _observe_with_deadline(ORIGIN, ("/",), PRIVATE_MARKER, self.deadline_initial(),
                                       _worker=stalled_request_worker, _timeout=0.5)
        self.assertLess(time.monotonic() - before, 2)
        self.assertEqual(result["reason_code"], "connection_failed")
        self.assertEqual(result["request_count"], 2)
        self.assertEqual(result["security_headers"], "fail")
        self.assertEqual(result["cookie_attributes"], "unverified")
        self.assertEqual({process.pid for process in multiprocessing.active_children()}, existing_children)
        self.assert_sanitized(result)

    def test_deadline_cancels_actual_collection_stalled_in_open_or_body(self):
        for worker in (stalled_open_worker, stalled_body_worker):
            with self.subTest(worker=worker.__name__):
                before = time.monotonic()
                result = _observe_with_deadline(ORIGIN, ("/",), PRIVATE_MARKER, self.deadline_initial(),
                                               _worker=worker, _timeout=0.1)
                self.assertLess(time.monotonic() - before, 1)
                self.assertEqual(result["reason_code"], "connection_failed")
                self.assertEqual(result["request_count"], 1)
                self.assertEqual(result["security_headers"], "unverified")
                self.assert_sanitized(result)

    def test_hard_deadline_also_bounds_unresponsive_open_or_worker_start(self):
        before = time.monotonic()
        result = _observe_with_deadline(ORIGIN, ("/",), PRIVATE_MARKER, self.deadline_initial(),
                                       _worker=stalled_before_open_worker, _timeout=0.2)
        self.assertLess(time.monotonic() - before, 2)
        self.assertEqual(result["reason_code"], "connection_failed")
        self.assertEqual(result["request_count"], 0)
        self.assert_sanitized(result)

    def test_deadline_worker_returns_only_sanitized_observations(self):
        result = _observe_with_deadline(ORIGIN, ("/",), PRIVATE_MARKER, self.deadline_initial(),
                                       _worker=successful_worker, _timeout=1)
        self.assertEqual(result["reason_code"], "partial_observation")
        self.assertEqual(result["request_count"], 1)
        self.assertEqual(result["https"], "pass")
        self.assert_sanitized(result)

    def test_unsupported_or_failed_worker_setup_fails_closed_before_any_network(self):
        with patch("scripts.security_http.multiprocessing.get_all_start_methods", return_value=["spawn"]), \
                patch("scripts.security_http.multiprocessing.get_context") as context:
            result = _observe_with_deadline(ORIGIN, ("/",), PRIVATE_MARKER, self.deadline_initial())
        context.assert_not_called()
        self.assertEqual(result["reason_code"], "connection_failed")
        self.assertEqual(result["request_count"], 0)
        self.assert_sanitized(result)
        with patch("scripts.security_http.multiprocessing.get_context", side_effect=OSError(PRIVATE_MARKER)):
            result = _observe_with_deadline(ORIGIN, ("/",), PRIVATE_MARKER, self.deadline_initial())
        self.assertEqual(result["reason_code"], "connection_failed")
        self.assert_sanitized(result)


if __name__ == "__main__":
    unittest.main()

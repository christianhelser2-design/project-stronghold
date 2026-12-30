"""Bounded HTTP observations; these do not establish application security.

Only caller-listed read-only paths are requested. The header observation covers
X-Content-Type-Options, positive HSTS max-age and a recognized Referrer-Policy;
it does not evaluate CSP or prove the platform's authentication/authorization.
Cookie observations cover a small explicit set of conventional session names,
not every cookie and not an authentication implementation review.

The real-network observer requires a Linux/POSIX fork-capable runtime to enforce
hard deadlines without re-executing its caller. Other runtimes fail closed.

An injected opener is a synthetic test transport with the same ``open`` method
as urllib's redirect-disabled opener. It must not follow redirects itself.
No URL, header, cookie value, response body or exception text leaves this module.
"""
from datetime import datetime, timezone
from http.cookies import CookieError, SimpleCookie
import ipaddress
import multiprocessing
import re
import ssl
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, OpenerDirector, Request, build_opener


MAX_REQUESTS = 5
REQUEST_TIMEOUT = 10
MAX_RESPONSE_BYTES = 1024 * 1024
MAX_HEADER_BYTES = 8192
REASON_CODES = frozenset({
    "observed", "partial_observation", "invalid_target", "invalid_paths",
    "invalid_credential", "connection_failed", "http_error", "redirect_blocked",
    "request_limit", "response_too_large", "malformed_response",
})
_REDIRECTS = frozenset({301, 302, 303, 307, 308})
_SESSION_NAMES = frozenset({
    "session", "sessionid", "session_id", "sid", "connect.sid", "jsessionid",
    "phpsessid", "asp.net_sessionid", "next-auth.session-token",
    "authjs.session-token",
})
_REFERRER_POLICIES = frozenset({
    "no-referrer", "no-referrer-when-downgrade", "same-origin", "origin",
    "strict-origin", "origin-when-cross-origin", "strict-origin-when-cross-origin",
})


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _make_opener():
    return build_opener(_NoRedirect(), HTTPSHandler(context=ssl.create_default_context()))


def _origin(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 2048:
        raise ValueError("invalid target")
    if (any(ord(char) < 33 or ord(char) > 126 for char in value)
            or "?" in value or "#" in value):
        raise ValueError("invalid target")
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or not parsed.netloc or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment
            or parsed.path not in ("", "/") or parsed.port not in (None, 443)):
        raise ValueError("invalid target")
    host = parsed.hostname
    if not host or host.endswith(".") or parsed.netloc.endswith(":"):
        raise ValueError("invalid target")
    try:
        address = ipaddress.ip_address(host)
        host = f"[{address}]" if address.version == 6 else str(address)
    except ValueError:
        if (len(host) > 253 or not all(re.fullmatch(
                r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                for label in host.split("."))):
            raise ValueError("invalid target") from None
    return "https://" + host


def _path(value):
    # Deliberately excludes percent-encoding, queries and unusual route syntax.
    if (not isinstance(value, str) or len(value) > 2048
            or not re.fullmatch(r"/[A-Za-z0-9._~/-]*", value)
            or "//" in value or any(part in (".", "..") for part in value.split("/"))):
        raise ValueError("invalid paths")
    return value


def _header(headers, name):
    values = headers.get_all(name, [])
    if not isinstance(values, list) or len(values) > 100:
        raise ValueError("invalid headers")
    for value in values:
        if (not isinstance(value, str) or len(value) > MAX_HEADER_BYTES
                or any(ord(char) < 32 or ord(char) == 127 for char in value)):
            raise ValueError("invalid headers")
    return values


def _headers_status(headers):
    statuses = []
    values = _header(headers, "X-Content-Type-Options")
    statuses.append("unverified" if not values else
                    "pass" if len(values) == 1 and values[0].strip().lower() == "nosniff" else "fail")
    values = _header(headers, "Strict-Transport-Security")
    if not values:
        statuses.append("unverified")
    elif len(values) != 1:
        statuses.append("fail")
    else:
        directives = [part.strip().split("=", 1) for part in values[0].split(";")]
        max_age = [part for part in directives if part[0].strip().lower() == "max-age"]
        age_value = max_age[0][1].strip() if len(max_age) == 1 and len(max_age[0]) == 2 else ""
        if re.fullmatch(r'"[0-9]+"', age_value):
            age_value = age_value[1:-1]
        if (len(max_age) != 1 or len(max_age[0]) != 2
                or not re.fullmatch(r"[0-9]+", age_value)):
            statuses.append("fail")
        else:
            statuses.append("pass" if age_value.strip("0") else "unverified")
    values = _header(headers, "Referrer-Policy")
    if not values:
        statuses.append("unverified")
    else:
        # Comma-delimited fallback values are valid; evaluate the final value.
        policy = values[-1].split(",")[-1].strip().lower()
        statuses.append("pass" if policy in _REFERRER_POLICIES else "unverified")
    return _combine(statuses)


def _is_session(name):
    name = name.lower()
    for prefix in ("__host-", "__secure-"):
        if name.startswith(prefix):
            name = name[len(prefix):]
            break
    # Auth.js can split large session tokens into numbered cookie chunks.
    name = re.sub(r"\.[0-9]+$", "", name)
    return name in _SESSION_NAMES


def _cookies_status(headers):
    statuses = []
    for value in _header(headers, "Set-Cookie"):
        candidate = value.split("=", 1)[0].strip()
        if not _is_session(candidate):
            continue
        cookie = SimpleCookie()
        try:
            cookie.load(value)
        except CookieError:
            statuses.append("unverified")
            continue
        if len(cookie) != 1 or candidate not in cookie:
            statuses.append("unverified")
            continue
        morsel = cookie[candidate]
        valid = (bool(morsel["secure"]) and bool(morsel["httponly"])
                 and morsel["samesite"].lower() in {"strict", "lax", "none"})
        if candidate.lower().startswith("__host-"):
            valid = valid and not morsel["domain"] and morsel["path"] == "/"
        statuses.append("pass" if valid else "fail")
    return _combine(statuses)


def _combine(statuses):
    if "fail" in statuses:
        return "fail"
    if not statuses or "unverified" in statuses:
        return "unverified"
    return "pass"


def _certificate_failure(error):
    return isinstance(error, ssl.SSLCertVerificationError) or (
        isinstance(error, URLError) and isinstance(error.reason, ssl.SSLCertVerificationError))


def _observe_site(origin, paths=("/",), *, token=None, opener=None, progress=None):
    """Return fixed-schema, value-free observations of explicit read-only paths.

    Redirects are followed only to another caller-listed path on the exact HTTPS
    origin. Authentication material is sent only as the supported Sites header.
    Missing access or evidence stays unverified. No network is used for invalid
    inputs, and errors expose only a fixed reason code.
    """
    result = {"https": "unverified", "security_headers": "unverified",
              "cookie_attributes": "unverified", "request_count": 0,
              "reason_code": "partial_observation",
              "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")}
    try:
        canonical_origin = _origin(origin)
    except (TypeError, ValueError):
        if isinstance(origin, str) and origin.lower().startswith("http://"):
            result["https"] = "fail"
        result["reason_code"] = "invalid_target"
        return result
    try:
        if not isinstance(paths, (tuple, list)) or not 1 <= len(paths) <= MAX_REQUESTS:
            raise ValueError("invalid paths")
        allowed_paths = tuple(dict.fromkeys(_path(path) for path in paths))
    except (TypeError, ValueError):
        result["reason_code"] = "invalid_paths"
        return result
    if token is not None and (not isinstance(token, str) or not 1 <= len(token) <= MAX_HEADER_BYTES
                              or any(ord(char) < 33 or ord(char) > 126 for char in token)):
        result["reason_code"] = "invalid_credential"
        return result
    if opener is None:
        return _observe_with_deadline(canonical_origin, allowed_paths, token, result)
    try:
        transport = opener if opener is not None else _make_opener()
        if isinstance(transport, OpenerDirector) and any(
                isinstance(handler, HTTPRedirectHandler) and not isinstance(handler, _NoRedirect)
                for handler in transport.handlers):
            result["reason_code"] = "invalid_target"
            return result
    except Exception:
        result["reason_code"] = "connection_failed"
        return result
    header_statuses, cookie_statuses, completed = [], [], set()
    reason = "observed"
    stop = False
    for path in allowed_paths:
        if path in completed:
            continue
        current_path = path
        while True:
            if result["request_count"] >= MAX_REQUESTS:
                reason, stop = "request_limit", True
                break
            request_headers = {"User-Agent": "Stronghold-Security-Observation/1"}
            if token is not None:
                request_headers["OAI-Sites-Authorization"] = "Bearer " + token
            request = Request(canonical_origin + current_path, headers=request_headers, method="GET")
            result["request_count"] += 1
            if progress is not None:
                checkpoint = dict(result)
                checkpoint["security_headers"] = _combine(header_statuses)
                checkpoint["cookie_attributes"] = _combine(cookie_statuses)
                progress(checkpoint)
            response = None
            try:
                try:
                    response = transport.open(request, timeout=REQUEST_TIMEOUT)
                except HTTPError as error:
                    response = error
                except Exception as error:
                    if _certificate_failure(error):
                        result["https"] = "fail"
                    reason, stop = "connection_failed", True
                    break
                result["https"] = "pass"
                status = response.status
                if not isinstance(status, int) or isinstance(status, bool) or not 100 <= status <= 599:
                    raise ValueError("invalid status")
                # A test seam or nonstandard transport must not disguise a redirect.
                effective_url = response.geturl()
                effective = urlsplit(effective_url)
                if ("?" in effective_url or "#" in effective_url
                        or _origin(effective._replace(path="", query="", fragment="").geturl()) != canonical_origin
                        or effective.query or effective.fragment or _path(effective.path or "/") != current_path):
                    reason, stop = "redirect_blocked", True
                    break
                body = response.read(MAX_RESPONSE_BYTES + 1)
                if not isinstance(body, bytes):
                    raise ValueError("invalid body")
                if len(body) > MAX_RESPONSE_BYTES:
                    reason, stop = "response_too_large", True
                    break
                header_statuses.append(_headers_status(response.headers))
                cookie_statuses.append(_cookies_status(response.headers))
                if status in _REDIRECTS:
                    locations = _header(response.headers, "Location")
                    if len(locations) != 1:
                        reason, stop = "redirect_blocked", True
                        break
                    if "?" in locations[0] or "#" in locations[0]:
                        reason, stop = "redirect_blocked", True
                        break
                    redirect = urlsplit(urljoin(canonical_origin + current_path, locations[0]))
                    try:
                        redirected_origin = _origin(redirect._replace(path="", query="", fragment="").geturl())
                        redirected_path = _path(redirect.path or "/")
                    except (TypeError, ValueError):
                        reason, stop = "redirect_blocked", True
                        break
                    if (redirected_origin != canonical_origin or redirect.query or redirect.fragment
                            or redirected_path not in allowed_paths):
                        reason, stop = "redirect_blocked", True
                        break
                    current_path = redirected_path
                    continue
                if not 200 <= status < 300:
                    reason, stop = "http_error", True
                    break
                completed.add(current_path)
                break
            except Exception:
                reason, stop = "malformed_response", True
                break
            finally:
                if response is not None:
                    try:
                        response.close()
                    except Exception:
                        pass
        if stop:
            break
    if reason != "observed":
        header_statuses.append("unverified")
        cookie_statuses.append("unverified")
    result["security_headers"] = _combine(header_statuses)
    result["cookie_attributes"] = _combine(cookie_statuses)
    if reason == "observed" and (result["security_headers"] == "unverified"
                                 or result["cookie_attributes"] == "unverified"):
        reason = "partial_observation"
    result["reason_code"] = reason
    return result


def _observation_worker(connection, origin, paths, token):
    """Run real urllib in a cancellable child; send no raw response material."""
    try:
        def progress(checkpoint):
            connection.send(("started", time.monotonic(), checkpoint))

        result = _observe_site(origin, paths, token=token, opener=_make_opener(), progress=progress)
        connection.send(("done", result))
    except BaseException:
        # Exception text may contain the origin, response or credentials.
        pass
    finally:
        connection.close()


def _observe_with_deadline(origin, paths, token, initial, *, _worker=None, _timeout=None):
    """Bound DNS, socket/header acquisition and body reads, not just inactivity.

    Inputs travel through multiprocessing's in-memory pipe, never command-line
    arguments or files. Progress carries fixed-schema observations only. The
    private worker/timeout overrides exist solely for short synthetic tests.
    """
    timeout = REQUEST_TIMEOUT if _timeout is None else _timeout
    latest = dict(initial)
    deadline = time.monotonic() + timeout
    receiver = sender = process = None
    started = False
    try:
        # Fork never re-executes caller code or prints spawn/bootstrap traces.
        # The supported project's Linux/POSIX runtime provides this primitive.
        if "fork" not in multiprocessing.get_all_start_methods():
            raise RuntimeError("unsupported worker runtime")
        context = multiprocessing.get_context("fork")
        receiver, sender = context.Pipe(duplex=False)
        process = context.Process(target=_observation_worker if _worker is None else _worker,
                                  args=(sender, origin, paths, token), daemon=True)
        process.start()
        started = True
        sender.close()
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not receiver.poll(remaining):
                break
            message = receiver.recv()
            if message[0] == "started":
                event_time, checkpoint = message[1:]
                if event_time > deadline or time.monotonic() > event_time + timeout:
                    break
                latest = checkpoint
                deadline = event_time + timeout
            elif message[0] == "done":
                if time.monotonic() <= deadline:
                    return message[1]
                break
            else:
                break
    except Exception:
        pass
    finally:
        if sender is not None:
            sender.close()
        if receiver is not None:
            receiver.close()
        if started:
            # No executor/context-manager shutdown that can wait indefinitely.
            if process.is_alive():
                process.terminate()
            process.join(timeout=0.05)
            if process.is_alive():
                process.kill()
                process.join(timeout=0.05)
            if not process.is_alive():
                process.close()
    latest = dict(latest)
    latest["reason_code"] = "connection_failed"
    for key in ("security_headers", "cookie_attributes"):
        if latest[key] != "fail":
            latest[key] = "unverified"
    return latest


def observe_site(origin, paths=("/",), *, token=None, opener=None):
    """Observe explicit read-only paths with a hard real-transport deadline.

    The default transport is cancellable across DNS, open, headers and body.
    ``opener`` is exclusively an in-process synthetic-test seam; it must never
    follow redirects and makes no production deadline claim.
    """
    return _observe_site(origin, paths, token=token, opener=opener)

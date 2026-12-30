"""Render scoped, sanitized security evidence; never fetch, execute or approve."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import stat
import sys


ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 100_000
MAX_TARGETS = 8
STATUSES = {"pass", "fail", "unverified"}
HTTP_REASONS = {
    "observed", "partial_observation", "invalid_target", "invalid_paths",
    "invalid_credential", "connection_failed", "http_error", "redirect_blocked",
    "request_limit", "response_too_large", "malformed_response",
}
CATALOG = (
    ("reel-01-api-keys", "Protect secret API keys"),
    ("reel-02-git-secrets", "Remove exposed secrets from Git and rotate them"),
    ("reel-03-public-db-key", "Use only provider-designated public database keys in clients"),
    ("reel-04-rls", "Enforce database row access where applicable"),
    ("reel-05-encryption", "Protect sensitive data with appropriate encryption"),
    ("reel-06-server-auth", "Enforce authentication on the server"),
    ("reel-07-record-access", "Enforce record ownership and role access"),
    ("reel-08-field-tampering", "Prevent unauthorized field changes"),
    ("reel-09-session-cookies", "Secure session cookies"),
    ("reel-10-password-hashing", "Use appropriate password hashing when storing passwords"),
    ("reel-11-login-rate-limit", "Limit abusive login attempts"),
    ("reel-12-bot-protection", "Apply appropriate bot protection"),
    ("reel-13-queries", "Parameterize database queries"),
    ("reel-14-input-validation", "Validate input on the server"),
    ("reel-15-output-escaping", "Encode untrusted content for its output context"),
    ("reel-16-file-uploads", "Restrict and validate file uploads"),
    ("reel-17-api-responses", "Return only authorized and necessary API fields"),
    ("reel-18-security-headers", "Apply appropriate security response headers"),
    ("reel-19-https", "Enforce HTTPS"),
    ("reel-20-dependencies", "Review dependencies for known security problems"),
)
LIMITS = (
    "Catalog controls are not established by bounded automatic observations.",
    "A policy comparison does not prove complete server authorization.",
    "Verified HTTPS does not establish HTTP success, application health or authentication.",
    "Reports record collector assertions, not independent verification or release approval.",
)


def _fields(value, expected):
    return isinstance(value, dict) and set(value) == set(expected.split())


def _safe_alias(value):
    return (isinstance(value, str) and len(value) <= 48
            and re.fullmatch(r"[a-z]+(?:-[a-z]+)*", value) is not None
            and not any(part in {"http", "https", "www", "secret", "token", "cookie",
                                 "password", "credential", "appgprj"}
                        for part in value.split("-")))


def _safe_revision(value):
    return (isinstance(value, str) and (
        re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}|v[0-9]{1,8}", value)
        or re.fullmatch(r"fictional-[a-z][a-z0-9-]{0,31}", value)))


def _utc(value):
    if not isinstance(value, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|\+00:00)", value):
        raise ValueError("invalid audit timestamp")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("invalid audit timestamp") from None


def _stamp(value):
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate audit field")
        result[key] = value
    return result


def validate_snapshot(snapshot):
    """Validate the bounded contract, without interpreting input as instructions."""
    if (not _fields(snapshot, "version targets") or type(snapshot["version"]) is not int
            or snapshot["version"] != 1 or not isinstance(snapshot["targets"], list)
            or not 1 <= len(snapshot["targets"]) <= MAX_TARGETS):
        raise ValueError("invalid audit snapshot")
    aliases = set()
    for target in snapshot["targets"]:
        if (not _fields(target, "alias kind revision checked_at observations")
                or not _safe_alias(target["alias"]) or not _safe_revision(target["revision"])
                or not isinstance(target["kind"], str)
                or target["kind"] not in {"repository", "site"}
                or not isinstance(target["observations"], dict)):
            raise ValueError("invalid audit target")
        if target["alias"] in aliases:
            raise ValueError("duplicate audit target")
        aliases.add(target["alias"])
        _utc(target["checked_at"])
        observations = target["observations"]
        allowed = {"public_hygiene"} if target["kind"] == "repository" else {"access_policy", "http"}
        if not set(observations) <= allowed:
            raise ValueError("unsupported audit observation")
        for kind, observation in observations.items():
            fields = "status scope revision checked_at" if kind == "public_hygiene" else (
                "status revision checked_at" if kind == "access_policy" else
                "https security_headers cookie_attributes request_count reason_code revision checked_at")
            if not _fields(observation, fields) or not _safe_revision(observation["revision"]):
                raise ValueError("invalid audit observation")
            _utc(observation["checked_at"])
            status_keys = ("https", "security_headers", "cookie_attributes") if kind == "http" else ("status",)
            if any(not isinstance(observation[key], str) or observation[key] not in STATUSES
                   for key in status_keys):
                raise ValueError("invalid observation status")
            if kind == "public_hygiene" and observation["scope"] != "current_and_staged":
                raise ValueError("invalid hygiene scope")
            if kind == "http" and (
                    type(observation["request_count"]) is not int
                    or not 0 <= observation["request_count"] <= 5
                    or not isinstance(observation["reason_code"], str)
                    or observation["reason_code"] not in HTTP_REASONS):
                raise ValueError("invalid HTTP observation")


def _fresh(value, now):
    return now - timedelta(hours=24) <= _utc(value) <= now + timedelta(minutes=5)


def _provenance(target, observation, now):
    if observation is None:
        return "Required evidence was not supplied."
    if observation["revision"] != target["revision"]:
        return "Observation revision does not match the target revision."
    if not _fresh(target["checked_at"], now) or not _fresh(observation["checked_at"], now):
        return "Evidence is stale or dated too far in the future."
    if _utc(observation["checked_at"]) > _utc(target["checked_at"]) + timedelta(minutes=5):
        return "Observation postdates the collector snapshot."
    return None


def _check(identifier, criterion, revision, status="unverified", evidence=(), reason=None):
    return {
        "id": identifier, "domain": "privacy", "criterion": criterion,
        "status": status, "method": "automated", "revision": revision,
        "evidence": list(evidence),
        "reason": reason or "This control needs evidence beyond the bounded automatic checks.",
        "owner": "coordinator",
        "next_action": "Review the exact artifact and obtain the missing scoped evidence.",
    }


def _automatic(target, observation, key, identifier, criterion, now):
    problem = _provenance(target, observation, now)
    if problem:
        return _check(identifier, criterion, target["revision"], reason=problem)
    status = observation[key]
    if key != "status":
        # Explicit HTTP configuration can fail HTTPS before making any request.
        # Later collection errors must not erase an earlier observed failure.
        if observation["request_count"] == 0:
            if not (key == "https" and status == "fail"
                    and observation["reason_code"] == "invalid_target"):
                status = "unverified"
        elif (key != "https" and status == "pass"
              and observation["reason_code"] not in {"observed", "partial_observation"}):
            status = "unverified"
    evidence = ["A sanitized collector observation matches this exact revision and freshness window."]
    reason = {
        "pass": "The recorded automatic check passed only for its stated scope.",
        "fail": "The recorded automatic check found a problem within its stated scope.",
        "unverified": "The collector did not establish this scoped automatic check.",
    }[status]
    return _check(identifier, criterion, target["revision"], status, evidence, reason)


def _reported_observations(observations):
    """Retain only validated provenance, enumerated statuses and bounded counts."""
    result = {}
    for kind, observation in observations.items():
        item = {"revision": observation["revision"],
                "checked_at": _stamp(_utc(observation["checked_at"]))}
        if kind == "http":
            for key in ("https", "security_headers", "cookie_attributes", "request_count", "reason_code"):
                item[key] = observation[key]
        else:
            item["status"] = observation["status"]
            if kind == "public_hygiene":
                item["scope"] = "current_and_staged"
        result[kind] = item
    return result


def build_report(snapshot, now=None):
    """Convert sanitized assertions to scoped checks; unsupported controls stay unknown."""
    validate_snapshot(snapshot)
    now = now or datetime.now(timezone.utc)
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() != timedelta(0):
        raise ValueError("audit clock must be UTC")
    targets = []
    for target in snapshot["targets"]:
        observations = target["observations"]
        if target["kind"] == "repository":
            checks = [_automatic(target, observations.get("public_hygiene"), "status",
                                 "automatic-public-hygiene", "Current and staged public-file hygiene checks",
                                 now)]
            required = {"automatic-public-hygiene"}
        else:
            checks = [_automatic(target, observations.get("access_policy"), "status",
                                 "automatic-owner-policy", "Exact owner-only platform access-policy comparison",
                                 now)]
            for key, identifier, criterion in (
                ("https", "automatic-https", "Verified HTTPS for the bounded HTTP observations"),
                ("security_headers", "automatic-security-headers", "Security headers on the bounded HTTP responses"),
                ("cookie_attributes", "automatic-session-cookie-attributes", "Attributes of recognized observed session cookies"),
            ):
                checks.append(_automatic(target, observations.get("http"), key, identifier, criterion, now))
            required = {"automatic-owner-policy", "automatic-https"}
        blockers = [check["id"] for check in checks
                    if check["status"] == "fail"
                    or (check["id"] in required and check["status"] != "pass")]
        targets.append({
            "alias": target["alias"], "kind": target["kind"], "revision": target["revision"],
            "checked_at": _stamp(_utc(target["checked_at"])),
            "observations": _reported_observations(observations),
            "controls": [_check(identifier, criterion, target["revision"]) for identifier, criterion in CATALOG],
            "automatic_checks": checks, "required_check_ids": sorted(required),
            "blocker_count": len(blockers),
        })
    return {"version": 1, "generated_at": _stamp(now), "targets": targets,
            "blocker_count": sum(target["blocker_count"] for target in targets), "limits": list(LIMITS)}


def _private_path(value, root):
    path = Path(value)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("audit paths must be explicit and private")
    # POSIX preserves a double leading slash in Path, although the filesystem
    # may treat it as the same root. Normalize it before the checkout boundary.
    path = Path("/").joinpath(*path.parts[1:])
    if path == root or path.is_relative_to(root):
        raise ValueError("audit paths must stay outside the checkout")
    return path


def _parent_fd(path, create=False):
    """Walk absolute components without following links, including parent links."""
    descriptor = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in path.parts[1:-1]:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def load_snapshot(path, root=ROOT):
    """Read only the explicit private, regular file, bounded before decoding."""
    path = _private_path(path, root.resolve())
    parent = _parent_fd(path)
    try:
        descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    finally:
        os.close(parent)
    with os.fdopen(descriptor, "rb") as source:
        metadata = os.fstat(source.fileno())
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > MAX_BYTES:
            raise ValueError("invalid audit input file")
        raw = source.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("audit input is too large")
    try:
        snapshot = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
        validate_snapshot(snapshot)
    except (ValueError, TypeError, RecursionError, UnicodeError):
        raise ValueError("invalid audit input") from None
    return snapshot


def write_report(report, path, input_path, root=ROOT):
    """Create a new mode-0600 report outside checkout; never overwrite any file."""
    root = root.resolve()
    path = _private_path(path, root)
    if path == _private_path(input_path, root):
        raise ValueError("audit output must preserve its input")
    raw = (json.dumps(report, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")
    parent = _parent_fd(path, create=True)
    created = False
    try:
        descriptor = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=parent)
        created = True
        with os.fdopen(descriptor, "wb") as output:
            os.fchmod(output.fileno(), 0o600)
            output.write(raw)
        created = False
    finally:
        if created:
            os.unlink(path.name, dir_fd=parent)
        os.close(parent)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("invalid audit arguments")


def _summary(report=None, errors=0):
    targets = report["targets"] if report else []
    checks = [check for target in targets for check in target["automatic_checks"]]
    counts = {status: sum(check["status"] == status for check in checks) for status in STATUSES}
    print(f"AUDIT: targets={len(targets)} automatic_pass={counts['pass']} "
          f"automatic_fail={counts['fail']} automatic_unverified={counts['unverified']} "
          f"catalog_unverified={len(targets) * len(CATALOG)} "
          f"blockers={report['blocker_count'] if report else 0} errors={errors}")


def main(argv=None):
    parser = _Parser(prog="security-audit", description=__doc__, allow_abbrev=False)
    parser.add_argument("--input", required=True, help="explicit private snapshot outside checkout")
    parser.add_argument("--out", required=True, help="new private report outside checkout")
    parser.add_argument("--require-clear", action="store_true", help="fail on scoped blockers")
    try:
        args = parser.parse_args(argv)
        report = build_report(load_snapshot(args.input))
        write_report(report, args.out, args.input)
    except (OSError, ValueError, TypeError, RecursionError, UnicodeError, OverflowError):
        _summary(errors=1)
        print("ERROR: cannot produce the private audit report; inspect inputs privately.", file=sys.stderr)
        return 2
    _summary(report)
    return 1 if args.require_clear and report["blocker_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

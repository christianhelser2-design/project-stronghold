"""Validate an explicit review record; never scan, fetch, approve or publish a resource."""
import argparse
from datetime import date
import json
from pathlib import Path
import sys


MAX_BYTES = 100_000
DOMAINS = {"accessibility", "privacy", "tracking", "rights", "functionality", "instruction"}
STATUSES = {"pass", "fail", "unverified", "not_applicable"}
METHODS = {"manual", "automated", "source"}
APP_PRIVACY_CHECKS = {
    "teacher-route-access",
    "family-export-private-data",
    "release-secrets",
    "release-dependencies",
}


def _text(value, maximum=2000):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= maximum
            and not any(ord(char) < 32 or ord(char) == 127 for char in value))


def _texts(value, *, empty=False):
    return (isinstance(value, list) and len(value) <= 40 and (empty or bool(value))
            and all(_text(item) for item in value))


def _fields(value, expected):
    return isinstance(value, dict) and set(value) == set(expected.split())


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate keys")
        result[key] = value
    return result


def validate_record(record):
    """Raise a value-free error for a malformed record. Evidence truth is a human check."""
    if not _fields(record, "version synthetic scope checked_at checks review"):
        raise ValueError("review record fields do not match the contract")
    if type(record["version"]) is not int or record["version"] != 1:
        raise ValueError("review version must be integer 1")
    if type(record["synthetic"]) is not bool:
        raise ValueError("synthetic flag must be a boolean")
    scope = record["scope"]
    if (not _fields(scope, "artifact revision audience author included excluded")
            or not all(_text(scope[key], 300) for key in ("artifact", "revision", "author"))
            or not isinstance(scope["audience"], str)
            or scope["audience"] not in {"teacher", "student", "family", "colleague", "public"}
            or not _texts(scope["included"]) or not _texts(scope["excluded"])):
        raise ValueError("review scope must identify artifact, revision, audience and limits")
    try:
        if not isinstance(record["checked_at"], str) or len(record["checked_at"]) != 10:
            raise ValueError
        checked = date.fromisoformat(record["checked_at"])
        if checked.isoformat() != record["checked_at"]:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError("review date must be ISO YYYY-MM-DD") from None
    checks = record["checks"]
    if not isinstance(checks, list) or not 6 <= len(checks) <= 100:
        raise ValueError("review must include bounded checks for all six domains")
    ids, domains = set(), set()
    for check in checks:
        if not _fields(check, "id domain criterion status method revision evidence reason owner next_action"):
            raise ValueError("review check fields do not match the contract")
        if (not all(_text(check[key]) for key in
                    ("id", "criterion", "revision", "reason", "owner", "next_action"))
                or not isinstance(check["domain"], str) or check["domain"] not in DOMAINS
                or not isinstance(check["status"], str) or check["status"] not in STATUSES
                or not isinstance(check["method"], str) or check["method"] not in METHODS
                or not _texts(check["evidence"], empty=True)):
            raise ValueError("review check needs bounded fields, status, method and evidence")
        if check["id"] in ids:
            raise ValueError("review check identifiers must be unique")
        ids.add(check["id"])
        domains.add(check["domain"])
        if check["status"] in {"pass", "fail", "not_applicable"} and not check["evidence"]:
            raise ValueError("observed results and applicability decisions require evidence")
    if domains != DOMAINS:
        raise ValueError("review must cover all six domains explicitly")
    review = record["review"]
    if (not _fields(review, "reviewer independent revision status evidence reason")
            or type(review["independent"]) is not bool
            or not _text(review["revision"], 300) or not _text(review["reason"])
            or not isinstance(review["status"], str)
            or review["status"] not in {"pass", "fail", "unverified"}
            or not _texts(review["evidence"], empty=True)
            or (review["reviewer"] is not None and not _text(review["reviewer"], 300))):
        raise ValueError("independent review fields do not match the contract")
    if review["status"] != "unverified" and (not review["reviewer"] or not review["evidence"]):
        raise ValueError("completed independent review needs reviewer and evidence")
    if review["independent"] and (not review["reviewer"] or review["reviewer"] == scope["author"]):
        raise ValueError("independent reviewer must be distinct from the author")


def release_blockers(record, expected_revision, expected_artifact, *, app_release=False):
    """Check record consistency only; passing never grants publication permission."""
    validate_record(record)
    if not _text(expected_revision, 300) or not _text(expected_artifact, 300):
        raise ValueError("expected artifact and revision must be nonempty bounded text")
    blockers = []
    checks = record["checks"]
    if record["synthetic"]:
        blockers.append("invented evidence cannot clear a real release")
    if record["scope"]["artifact"] != expected_artifact:
        blockers.append("record describes a different artifact")
    if record["scope"]["revision"] != expected_revision:
        blockers.append("record does not match the requested revision")
    if any(check["revision"] != expected_revision for check in checks):
        blockers.append("one or more checks describe a different revision")
    if any(check["status"] in {"fail", "unverified"} for check in checks):
        blockers.append("one or more checks are failed or unverified")
    if app_release:
        privacy = {check["id"]: check for check in checks if check["domain"] == "privacy"}
        if APP_PRIVACY_CHECKS - privacy.keys():
            blockers.append("app release is missing required privacy/security checks")
        if any(privacy.get(check_id, {}).get("status") == "not_applicable"
               for check_id in ("release-secrets", "release-dependencies")):
            blockers.append("app release requires secrets and dependency inventory evidence")
    accessible = [check for check in checks if check["domain"] == "accessibility"]
    if any(check["status"] != "not_applicable" for check in accessible) and not any(
        check["method"] == "manual" and check["status"] == "pass"
        and check["revision"] == expected_revision for check in accessible
    ):
        blockers.append("applicable accessibility review lacks a manual passing check")
    review = record["review"]
    if (review["status"] != "pass" or not review["independent"]
            or review["revision"] != expected_revision):
        blockers.append("independent review is incomplete or describes a different revision")
    return blockers


def load_record(path):
    """Read only the explicit input, bounded before parsing; references stay inert."""
    with Path(path).open("rb") as source:
        raw = source.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("review record is too large")
    try:
        record = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
        validate_record(record)
    except (ValueError, TypeError, RecursionError, UnicodeError):
        raise ValueError("invalid review record") from None
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="explicit JSON record outside this public repo for real work")
    parser.add_argument("--artifact", required=True, help="exact intended artifact identity")
    parser.add_argument("--revision", required=True, help="exact intended artifact revision")
    parser.add_argument("--app-release", action="store_true",
                        help="require the app release privacy/security checks")
    parser.add_argument("--require-ready", action="store_true", help="fail if any recorded release-review blocker remains")
    args = parser.parse_args(argv)
    try:
        record = load_record(args.input)
        blockers = release_blockers(record, args.revision, args.artifact, app_release=args.app_release)
    except (OSError, ValueError, TypeError):
        print("ERROR: cannot validate resource review; inspect the input privately.", file=sys.stderr)
        return 2
    print("VALID: review record contract.")
    if record["synthetic"]:
        print("SYNTHETIC: invented demonstration only.")
    if blockers:
        print("RELEASE REVIEW BLOCKED:")
        for blocker in blockers:
            print(f"- {blocker}")
    else:
        print("RECORDED CHECKS COMPLETE: ready for an authorized release decision.")
    print("No resource was inspected, fetched or published by this command. Evidence truth, scope completeness and compliance remain human review responsibilities.")
    return 1 if args.require_ready and blockers else 0


if __name__ == "__main__":
    raise SystemExit(main())

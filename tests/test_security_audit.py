"""Wholly invented snapshots test scoped evidence and private report boundaries."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

from scripts import security_audit as audit
from scripts.resource_review import validate_record


ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2031, 1, 2, 3, 4, 5, tzinfo=timezone.utc)


def stamp(value):
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def fixture(now=NOW):
    provenance = {"revision": "fictional-v1", "checked_at": stamp(now)}
    return {"version": 1, "targets": [
        {"alias": "fictional-repository", "kind": "repository", **provenance,
         "observations": {"public_hygiene": {**provenance, "status": "pass",
                                             "scope": "current_and_staged"}}},
        {"alias": "fictional-site", "kind": "site", **provenance,
         "observations": {
             "access_policy": {**provenance, "status": "pass"},
             "http": {**provenance, "https": "pass", "security_headers": "unverified",
                      "cookie_attributes": "unverified", "request_count": 1,
                      "reason_code": "observed"}}},
    ]}


def checks(report, target=1):
    return {check["id"]: check for check in report["targets"][target]["automatic_checks"]}


class SecurityAuditTests(unittest.TestCase):
    def test_twenty_stable_catalog_controls_are_separate_from_scoped_passes(self):
        report = audit.build_report(fixture(), NOW)
        self.assertEqual(len(audit.CATALOG), 20)
        self.assertEqual(len({entry[0] for entry in audit.CATALOG}), 20)
        self.assertEqual([entry[0].split("-")[1] for entry in audit.CATALOG],
                         [f"{number:02}" for number in range(1, 21)])
        self.assertEqual(report["blocker_count"], 0)
        for target in report["targets"]:
            self.assertEqual(len(target["controls"]), 20)
            self.assertTrue(all(check["status"] == "unverified" for check in target["controls"]))
        self.assertEqual(checks(report)["automatic-owner-policy"]["status"], "pass")
        self.assertEqual(checks(report)["automatic-https"]["status"], "pass")

    def test_generated_checks_fit_the_existing_resource_review_vocabulary(self):
        target = audit.build_report(fixture(), NOW)["targets"][1]
        generated = target["controls"] + target["automatic_checks"]
        domain_checks = []
        for domain in ("accessibility", "tracking", "rights", "functionality", "instruction"):
            item = deepcopy(generated[0])
            item.update(id="fictional-" + domain, domain=domain)
            domain_checks.append(item)
        record = {
            "version": 1, "synthetic": True,
            "scope": {"artifact": "Invented artifact", "revision": "fictional-v1",
                      "audience": "teacher", "author": "fictional-author",
                      "included": ["Invented scope"], "excluded": ["Invented exclusion"]},
            "checked_at": "2031-01-02", "checks": generated + domain_checks,
            "review": {"reviewer": None, "independent": False, "revision": "fictional-v1",
                       "status": "unverified", "evidence": [], "reason": "Invented unperformed review"},
        }
        validate_record(record)

    def test_missing_scoped_baselines_block_without_promoting_other_controls(self):
        snapshot = fixture()
        for target in snapshot["targets"]:
            target["observations"] = {}
        report = audit.build_report(snapshot, NOW)
        self.assertEqual(report["blocker_count"], 3)
        self.assertTrue(all(check["status"] == "unverified" for check in checks(report).values()))

    def test_confirmed_optional_header_and_cookie_failures_also_block(self):
        for key in ("security_headers", "cookie_attributes"):
            with self.subTest(key=key):
                snapshot = fixture()
                snapshot["targets"][1]["observations"]["http"][key] = "fail"
                self.assertEqual(audit.build_report(snapshot, NOW)["blocker_count"], 1)

    def test_repository_failure_is_not_lost(self):
        for status in ("fail", "unverified"):
            snapshot = fixture()
            snapshot["targets"][0]["observations"]["public_hygiene"]["status"] = status
            report = audit.build_report(snapshot, NOW)
            self.assertEqual(report["blocker_count"], 1)
            self.assertEqual(checks(report, 0)["automatic-public-hygiene"]["status"], status)

    def test_revision_mismatches_cannot_reuse_prior_passes(self):
        for name, target_index in (("public_hygiene", 0), ("access_policy", 1), ("http", 1)):
            with self.subTest(observation=name):
                snapshot = fixture()
                snapshot["targets"][target_index]["observations"][name]["revision"] = "fictional-v2"
                report = audit.build_report(snapshot, NOW)
                self.assertGreater(report["blocker_count"], 0)
                self.assertNotIn("fail", [check["status"] for check in checks(report, target_index).values()])

    def test_stale_and_future_targets_invalidate_all_their_automatic_results(self):
        for delta in (timedelta(hours=-24, seconds=-1), timedelta(minutes=5, seconds=1)):
            with self.subTest(delta=delta):
                snapshot = fixture()
                snapshot["targets"][1]["checked_at"] = stamp(NOW + delta)
                report = audit.build_report(snapshot, NOW)
                self.assertTrue(all(check["status"] == "unverified" for check in checks(report).values()))
                self.assertEqual(report["targets"][1]["blocker_count"], 2)

    def test_stale_or_future_observation_is_unverified_even_with_fresh_target(self):
        for delta in (timedelta(hours=-24, seconds=-1), timedelta(minutes=5, seconds=1)):
            snapshot = fixture()
            snapshot["targets"][1]["observations"]["access_policy"]["checked_at"] = stamp(NOW + delta)
            report = audit.build_report(snapshot, NOW)
            self.assertEqual(checks(report)["automatic-owner-policy"]["status"], "unverified")
            self.assertEqual(report["blocker_count"], 1)

    def test_freshness_boundary_is_inclusive_and_utc_is_normalized(self):
        for delta in (timedelta(hours=-24), timedelta(minutes=5)):
            snapshot = fixture(NOW + delta)
            self.assertEqual(audit.build_report(snapshot, NOW)["blocker_count"], 0)
        snapshot = fixture()
        snapshot["targets"][0]["checked_at"] = stamp(NOW).replace("Z", "+00:00")
        self.assertEqual(audit.build_report(snapshot, NOW)["targets"][0]["checked_at"], stamp(NOW))

    def test_observation_cannot_postdate_snapshot_beyond_clock_allowance(self):
        snapshot = fixture()
        snapshot["targets"][1]["observations"]["http"]["checked_at"] = stamp(NOW + timedelta(minutes=6))
        report = audit.build_report(snapshot, NOW + timedelta(minutes=6))
        self.assertEqual(checks(report)["automatic-https"]["status"], "unverified")

    def test_http_pass_requires_recorded_requests_and_partial_headers_stay_unknown(self):
        snapshot = fixture()
        snapshot["targets"][1]["observations"]["http"]["request_count"] = 0
        report = audit.build_report(snapshot, NOW)
        self.assertEqual(checks(report)["automatic-https"]["status"], "unverified")
        snapshot = fixture()
        snapshot["targets"][1]["observations"]["http"].update(
            security_headers="pass", cookie_attributes="pass", reason_code="connection_failed")
        report = audit.build_report(snapshot, NOW)
        self.assertEqual(checks(report)["automatic-security-headers"]["status"], "unverified")
        self.assertEqual(checks(report)["automatic-session-cookie-attributes"]["status"], "unverified")

    def test_positive_request_https_observation_survives_http_error(self):
        snapshot = fixture()
        snapshot["targets"][1]["observations"]["http"]["reason_code"] = "http_error"
        report = audit.build_report(snapshot, NOW)
        self.assertEqual(checks(report)["automatic-https"]["status"], "pass")
        self.assertEqual(report["blocker_count"], 0)
        self.assertEqual(checks(report)["automatic-security-headers"]["status"], "unverified")

    def test_report_retains_individual_provenance_and_collection_limits(self):
        snapshot = fixture()
        earlier = stamp(NOW - timedelta(hours=23))
        observation = snapshot["targets"][1]["observations"]["http"]
        observation.update(checked_at=earlier, reason_code="http_error")
        report = audit.build_report(snapshot, NOW)
        target = report["targets"][1]
        self.assertEqual(target["checked_at"], stamp(NOW))
        self.assertEqual(target["observations"]["http"]["checked_at"], earlier)
        self.assertEqual(target["observations"]["http"]["request_count"], 1)
        self.assertEqual(target["observations"]["http"]["reason_code"], "http_error")
        self.assertEqual(target["observations"]["access_policy"]["checked_at"], stamp(NOW))
        observation["revision"] = "fictional-v2"
        report = audit.build_report(snapshot, NOW)
        self.assertEqual(report["targets"][1]["revision"], "fictional-v1")
        self.assertEqual(report["targets"][1]["observations"]["http"]["revision"], "fictional-v2")
        self.assertEqual(checks(report)["automatic-https"]["status"], "unverified")

    def test_collection_error_preserves_confirmed_failures_and_zero_request_https_failure(self):
        for reason in audit.HTTP_REASONS:
            snapshot = fixture()
            snapshot["targets"][1]["observations"]["http"].update(
                https="fail", security_headers="fail", cookie_attributes="fail", reason_code=reason)
            report = audit.build_report(snapshot, NOW)
            self.assertEqual(report["blocker_count"], 3)
        snapshot = fixture()
        snapshot["targets"][1]["observations"]["http"].update(
            https="fail", security_headers="fail", cookie_attributes="fail",
            request_count=0, reason_code="invalid_target")
        report = audit.build_report(snapshot, NOW)
        self.assertEqual(checks(report)["automatic-https"]["status"], "fail")
        self.assertEqual(checks(report)["automatic-security-headers"]["status"], "unverified")
        self.assertEqual(checks(report)["automatic-session-cookie-attributes"]["status"], "unverified")
        self.assertEqual(report["blocker_count"], 1)

    def test_unknown_fields_types_and_incompatible_observations_are_rejected(self):
        variants = []
        snapshot = fixture()
        snapshot["extra"] = "invented"
        variants.append(snapshot)
        for value in (True, "1", 2):
            snapshot = fixture()
            snapshot["version"] = value
            variants.append(snapshot)
        snapshot = fixture()
        snapshot["targets"][0]["observations"]["http"] = {}
        variants.append(snapshot)
        for value in (True, -1, 6, "1"):
            snapshot = fixture()
            snapshot["targets"][1]["observations"]["http"]["request_count"] = value
            variants.append(snapshot)
        for field, value in (("reason_code", "invented-unknown"), ("https", []),
                             ("cookie_attributes", "not_applicable")):
            snapshot = fixture()
            snapshot["targets"][1]["observations"]["http"][field] = value
            variants.append(snapshot)
        for snapshot in variants:
            with self.subTest(snapshot_type=type(snapshot)):
                with self.assertRaises(ValueError):
                    audit.validate_snapshot(snapshot)

    def test_target_count_duplicate_aliases_and_missing_provenance_are_rejected(self):
        for targets in ([], fixture()["targets"] * 5, [fixture()["targets"][0]] * 2):
            snapshot = {"version": 1, "targets": targets}
            with self.assertRaises(ValueError):
                audit.validate_snapshot(snapshot)
        for field in ("checked_at", "revision"):
            snapshot = fixture()
            del snapshot["targets"][1]["observations"]["http"][field]
            with self.assertRaises(ValueError):
                audit.validate_snapshot(snapshot)

    def test_unsafe_identifiers_and_non_utc_dates_never_enter_report(self):
        for field, value in (("alias", "https://example.com/invented"),
                             ("alias", "fictional-token"), ("alias", "appgprj_invented"),
                             ("revision", "sk-invented-marker"),
                             ("revision", "appgprj_invented"),
                             ("checked_at", "2031-01-02T03:04:05+02:00"),
                             ("checked_at", "2031-02-31T03:04:05Z")):
            snapshot = fixture()
            snapshot["targets"][0][field] = value
            with self.assertRaises(ValueError) as caught:
                audit.build_report(snapshot, NOW)
            self.assertNotIn(value, str(caught.exception))
        for revision in ("a" * 40, "b" * 64, "v12", "fictional-revision"):
            snapshot = fixture()
            snapshot["targets"][0]["revision"] = revision
            audit.validate_snapshot(snapshot)

    def test_raw_http_data_and_instructions_are_rejected_not_executed(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "invented-marker"
            for field, value in (("body", "invented-private-body"),
                                 ("command", f"touch {marker}"), ("headers", {})):
                snapshot = fixture()
                snapshot["targets"][1]["observations"]["http"][field] = value
                with self.assertRaises(ValueError):
                    audit.build_report(snapshot, NOW)
            self.assertFalse(marker.exists())

    def test_private_input_is_bounded_before_decode_and_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.local.json"
            for raw in (b'{"version":1,"version":1,"targets":[]}',
                        b'{"targets":[{"observations":{"http":{"https":"pass","https":"fail"}}}]}',
                        b"[" * 2000, b"x" * (audit.MAX_BYTES + 1), b"\xff"):
                with self.subTest(size=len(raw)):
                    path.write_bytes(raw)
                    with self.assertRaises(ValueError):
                        audit.load_snapshot(path)

    def test_paths_inside_checkout_relative_paths_and_symlinks_are_rejected(self):
        with self.assertRaises(ValueError):
            audit.load_snapshot(ROOT / "AGENTS.md")
        with self.assertRaises(ValueError):
            audit.load_snapshot("//" + str(ROOT / "AGENTS.md").lstrip("/"))
        with self.assertRaises(ValueError):
            audit.load_snapshot("snapshot.local.json")
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "source.local.json"
            source.write_text(json.dumps(fixture()))
            linked = base / "linked.local.json"
            linked.symlink_to(source)
            with self.assertRaises(OSError):
                audit.load_snapshot(linked)
            real_dir = base / "real"
            real_dir.mkdir()
            (real_dir / "source.local.json").write_text(source.read_text())
            link_dir = base / "link"
            link_dir.symlink_to(real_dir, target_is_directory=True)
            with self.assertRaises(OSError):
                audit.load_snapshot(link_dir / "source.local.json")
            with self.assertRaises(OSError):
                audit.write_report(audit.build_report(fixture(), NOW), link_dir / "out.json", source)
            self.assertFalse((real_dir / "out.json").exists())

    def test_new_reports_and_created_directories_are_private_and_never_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "source.local.json"
            source.write_text(json.dumps(fixture()))
            output = base / "new-private" / "nested" / "report.json"
            report = audit.build_report(audit.load_snapshot(source), NOW)
            audit.write_report(report, output, source)
            self.assertEqual(json.loads(output.read_text()), report)
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
            for parent in (output.parent, output.parent.parent):
                self.assertEqual(stat.S_IMODE(parent.stat().st_mode), 0o700)
            before = output.read_bytes()
            with self.assertRaises(FileExistsError):
                audit.write_report(report, output, source)
            self.assertEqual(output.read_bytes(), before)
            with self.assertRaises(ValueError):
                audit.write_report(report, source, source)
            with self.assertRaises(ValueError):
                audit.write_report(report, ROOT / "invented-report.local.json", source)

    def run_cli(self, *arguments):
        return subprocess.run([sys.executable, str(ROOT / "scripts/security_audit.py"), *arguments],
                              capture_output=True, text=True)

    def test_cli_gates_required_scoped_evidence_not_every_catalog_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "snapshot.local.json"
            source.write_text(json.dumps(fixture(datetime.now(timezone.utc))))
            output = base / "passing.json"
            result = self.run_cli("--input", str(source), "--out", str(output), "--require-clear")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("catalog_unverified=40 blockers=0 errors=0", result.stdout)
            self.assertNotIn("fictional", result.stdout + result.stderr)
            self.assertNotIn(str(base), result.stdout + result.stderr)
            snapshot = fixture(datetime.now(timezone.utc))
            snapshot["targets"][1]["observations"]["access_policy"]["status"] = "fail"
            source.write_text(json.dumps(snapshot))
            result = self.run_cli("--input", str(source), "--out", str(base / "blocked.json"), "--require-clear")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("blockers=1", result.stdout)
            result = self.run_cli("--input", str(source), "--out", str(base / "nongating.json"))
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_cli_missing_baseline_is_a_blocker_and_existing_output_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "snapshot.local.json"
            snapshot = fixture(datetime.now(timezone.utc))
            snapshot["targets"][0]["observations"] = {}
            source.write_text(json.dumps(snapshot))
            output = base / "report.json"
            result = self.run_cli("--input", str(source), "--out", str(output), "--require-clear")
            self.assertEqual(result.returncode, 1, result.stderr)
            before = output.read_bytes()
            result = self.run_cli("--input", str(source), "--out", str(output))
            self.assertEqual(result.returncode, 2)
            self.assertEqual(output.read_bytes(), before)

    def test_cli_errors_are_value_free_including_argparse_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "invented-sensitive-name.local.json"
            source.write_text('{"invented-sensitive-value":')
            cases = [
                ("--input", str(source), "--out", str(base / "out.json")),
                ("--invented-sensitive-option", "invented-sensitive-value"),
                ("--input", str(source)),
                ("--input", str(base / "missing.local.json"), "--out", str(base / "missing-out.json")),
            ]
            for arguments in cases:
                result = self.run_cli(*arguments)
                self.assertEqual(result.returncode, 2)
                self.assertIn("errors=1", result.stdout)
                self.assertNotIn("invented-sensitive", result.stdout + result.stderr)
                self.assertNotIn(str(base), result.stdout + result.stderr)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()

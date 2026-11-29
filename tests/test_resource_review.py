"""Invented review records exercise evidence gaps; these are not artifact audits."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.resource_review import APP_PRIVACY_CHECKS, MAX_BYTES, load_record, release_blockers, validate_record


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/resource-review.synthetic.json"
ARTIFACT = "Invented shape-arrangement instruction card"


class ResourceReviewTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(EXAMPLE.read_text())

    def complete_record(self):
        record = deepcopy(self.record)
        # All test text remains invented; False exercises the private-record contract.
        record["synthetic"] = False
        for check in record["checks"]:
            check.update(status="pass", evidence=["Invented evidence reference for this unit test only."])
        record["review"].update(reviewer="fictional-second-reviewer", independent=True,
                                status="pass", evidence=["Invented independent review receipt."])
        return record

    def test_incomplete_example_is_valid_without_being_ready(self):
        validate_record(self.record)
        blockers = release_blockers(self.record, "fictional-v1", ARTIFACT)
        self.assertIn("invented evidence cannot clear a real release", blockers)
        self.assertIn("one or more checks are failed or unverified", blockers)

    def test_complete_record_can_reach_release_decision_without_claiming_approval(self):
        self.assertEqual(release_blockers(self.complete_record(), "fictional-v1", ARTIFACT), [])

    def test_synthetic_label_cannot_clear_release_gate_even_with_passing_claims(self):
        record = self.complete_record()
        record["synthetic"] = True
        self.assertEqual(release_blockers(record, "fictional-v1", ARTIFACT),
                         ["invented evidence cannot clear a real release"])

    def test_every_review_domain_must_be_explicit(self):
        record = self.complete_record()
        record["checks"][-1]["domain"] = "rights"
        with self.assertRaisesRegex(ValueError, "six domains"):
            validate_record(record)

    def test_pass_fail_and_not_applicable_need_evidence(self):
        for status in ("pass", "fail", "not_applicable"):
            with self.subTest(status=status):
                record = deepcopy(self.record)
                record["checks"][0]["status"] = status
                with self.assertRaisesRegex(ValueError, "require evidence"):
                    validate_record(record)

    def test_not_applicable_keeps_rationale_and_supporting_evidence(self):
        record = self.complete_record()
        record["checks"][0]["status"] = "not_applicable"
        self.assertEqual(release_blockers(record, "fictional-v1", ARTIFACT), [])
        record["checks"][0]["reason"] = " "
        with self.assertRaises(ValueError):
            validate_record(record)

    def test_automated_accessibility_claim_alone_does_not_clear_review(self):
        record = self.complete_record()
        record["checks"][0]["method"] = "automated"
        self.assertIn("applicable accessibility review lacks a manual passing check",
                      release_blockers(record, "fictional-v1", ARTIFACT))

    def test_failed_or_unknown_check_remains_a_blocker(self):
        for status in ("fail", "unverified"):
            with self.subTest(status=status):
                record = self.complete_record()
                record["checks"][2]["status"] = status
                self.assertIn("one or more checks are failed or unverified",
                              release_blockers(record, "fictional-v1", ARTIFACT))

    def test_new_revision_does_not_reuse_old_passes(self):
        record = self.complete_record()
        blockers = release_blockers(record, "fictional-v2", ARTIFACT)
        self.assertIn("record does not match the requested revision", blockers)
        self.assertIn("one or more checks describe a different revision", blockers)
        record["scope"]["revision"] = "fictional-v2"
        self.assertIn("one or more checks describe a different revision",
                      release_blockers(record, "fictional-v2", ARTIFACT))

    def test_different_artifact_review_does_not_clear_release(self):
        self.assertIn("record describes a different artifact", release_blockers(
            self.complete_record(), "fictional-v1", "Different invented card"))

    def test_stale_independent_review_does_not_clear_release(self):
        record = self.complete_record()
        record["review"]["revision"] = "fictional-older"
        self.assertIn("independent review is incomplete or describes a different revision",
                      release_blockers(record, "fictional-v1", ARTIFACT))

    def test_self_review_and_unperformed_review_are_not_independent_passes(self):
        record = self.complete_record()
        record["review"]["reviewer"] = record["scope"]["author"]
        with self.assertRaisesRegex(ValueError, "distinct"):
            validate_record(record)
        record["review"]["independent"] = False
        self.assertIn("independent review is incomplete or describes a different revision",
                      release_blockers(record, "fictional-v1", ARTIFACT))

    def test_completed_review_needs_a_named_reviewer_and_evidence(self):
        for key, value in (("reviewer", None), ("evidence", [])):
            with self.subTest(key=key):
                record = self.complete_record()
                record["review"][key] = value
                with self.assertRaises(ValueError):
                    validate_record(record)

    def test_malformed_status_and_duplicate_ids_fail_safely(self):
        for replacement in ("unknown", [], None):
            with self.subTest(replacement=replacement):
                record = deepcopy(self.record)
                record["review"]["status"] = replacement
                with self.assertRaises(ValueError):
                    validate_record(record)
        record = deepcopy(self.record)
        record["checks"][1]["id"] = record["checks"][0]["id"]
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_record(record)

    def test_required_scope_and_date_are_checked(self):
        for value in ("2026-13-01", "yesterday", "20261128", None):
            with self.subTest(value=value):
                record = deepcopy(self.record)
                record["checked_at"] = value
                with self.assertRaises(ValueError):
                    validate_record(record)
        record = deepcopy(self.record)
        record["scope"]["excluded"] = []
        with self.assertRaises(ValueError):
            validate_record(record)

    def test_unexpected_fields_and_control_text_are_rejected(self):
        for key, value in (("additional", "invented extra field"), ("reason", "bad\x1btext")):
            with self.subTest(key=key):
                record = deepcopy(self.record)
                record["checks"][0][key] = value
                with self.assertRaises(ValueError):
                    validate_record(record)

    def run_cli(self, path, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/resource_review.py"),
                               "--input", str(path), "--artifact", ARTIFACT, "--revision", "fictional-v1", *args],
                              capture_output=True, text=True)

    def app_record(self):
        record = self.complete_record()
        privacy = next(check for check in record["checks"] if check["domain"] == "privacy")
        for check_id in sorted(APP_PRIVACY_CHECKS):
            record["checks"].append(dict(privacy, id=check_id))
        return record

    def test_app_mode_rejects_generic_omission_and_misclassified_check(self):
        blocker = "app release is missing required privacy/security checks"
        self.assertIn(blocker, release_blockers(
            self.complete_record(), "fictional-v1", ARTIFACT, app_release=True))
        record = self.app_record()
        self.assertEqual(release_blockers(record, "fictional-v1", ARTIFACT, app_release=True), [])
        next(check for check in record["checks"] if check["id"] == "family-export-private-data")[
            "domain"] = "functionality"
        self.assertIn(blocker, release_blockers(record, "fictional-v1", ARTIFACT, app_release=True))

    def test_app_mode_inventory_cannot_be_waived_and_unknown_remains_blocked(self):
        for check_id in ("release-secrets", "release-dependencies"):
            with self.subTest(check_id=check_id):
                record = self.app_record()
                check = next(check for check in record["checks"] if check["id"] == check_id)
                check["status"] = "not_applicable"
                self.assertIn("app release requires secrets and dependency inventory evidence",
                              release_blockers(record, "fictional-v1", ARTIFACT, app_release=True))
        record = self.app_record()
        next(check for check in record["checks"] if check["id"] == "teacher-route-access")[
            "status"] = "unverified"
        self.assertIn("one or more checks are failed or unverified",
                      release_blockers(record, "fictional-v1", ARTIFACT, app_release=True))

    def test_app_cli_reports_missing_rows_without_inspecting_a_site(self):
        result = self.run_cli(EXAMPLE, "--app-release", "--require-ready")
        self.assertEqual(result.returncode, 1)
        self.assertIn("app release is missing required privacy/security checks", result.stdout)
        self.assertIn("No resource was inspected", result.stdout)

    def test_cli_distinguishes_valid_record_from_release_readiness(self):
        result = self.run_cli(EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("VALID: review record contract", result.stdout)
        self.assertIn("RELEASE REVIEW BLOCKED", result.stdout)
        self.assertIn("No resource was inspected", result.stdout)
        self.assertEqual(self.run_cli(EXAMPLE, "--require-ready").returncode, 1)

    def test_cli_reads_no_evidence_files_or_links_and_never_echoes_record_content(self):
        with tempfile.TemporaryDirectory() as directory:
            record = self.complete_record()
            marker = Path(directory) / "must-not-exist"
            record["checks"][0]["evidence"] = [f"$(touch {marker})", "https://example.com/no-network"]
            path = Path(directory) / "review.json"
            source = json.dumps(record)
            path.write_text(source)
            result = self.run_cli(path, "--require-ready")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("touch", result.stdout + result.stderr)
            self.assertNotIn("example.com", result.stdout + result.stderr)
            self.assertFalse(marker.exists())
            self.assertEqual(path.read_text(), source)

    def test_input_errors_are_bounded_and_do_not_echo_content(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "review.json"
            for text in ('{"sensitive-marker":', '{"version":1,"version":1}',
                         '[' * 2000, 'x' * (MAX_BYTES + 1)):
                with self.subTest(length=len(text)):
                    path.write_text(text)
                    with self.assertRaises(ValueError):
                        load_record(path)
                    result = self.run_cli(path)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertNotIn("sensitive-marker", result.stderr)


if __name__ == "__main__":
    unittest.main()

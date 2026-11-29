"""Security decisions with invented bundles and a real local fake-scanner process."""
import contextlib
import copy
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from scripts import skill_gate as gate


def clean_report():
    statuses = []
    not_applicable = {"behavioral_ast", "behavioral_taint_tracking", "bundled_execution_surface",
                      "mcp_least_privilege", "meta_analyzer"}
    for analyzer in sorted(gate.REQUIRED_ANALYZERS):
        status = ("not_applicable" if analyzer in not_applicable else
                  "disabled" if analyzer in gate.SEMANTIC_ANALYZERS else "completed")
        work = 1 if status == "completed" else 0
        row = {"analyzer_id": analyzer, "status": status, "planned_work": work,
               "completed": work, "partial": 0, "skipped": 0, "failed": 0, "unaccounted": 0}
        if status != "completed":
            row["reason_code"] = "no_applicable_files" if status == "not_applicable" else "disabled_by_configuration"
        statuses.append(row)
    return {"execution_successful": True,
            "analysis_completeness": {"execution_successful": True, "status": "complete",
                                      "is_complete": True, "coverage_percent": 100.0,
                                      "total_components": 1, "scanned_components": 1, "fully_inspected_files": 1,
                                      "partially_inspected_files": 0, "entirely_uninspected_files": 0,
                                      "ledger_exceptions": [], "scope_exclusions": [], "limitations": [],
                                      "analyzer_statuses": statuses, "references": [],
                                      "findings_before_filtering": 0, "findings_after_filtering": 0},
            "risk_assessment": {"score": 0, "severity": "LOW", "recommendation": "SAFE",
                                "max_issue_severity": "NONE"},
            "metadata": {"skillspector_version": gate.VERSION, "llm_requested": False,
                         "llm_available": False, "inference_usage": []},
            "issues": [], "suppressed_count": 0, "suppressed": []}


class SkillGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.toolbox = self.base / "toolbox"
        self.runtime = self.toolbox / "skillspector"
        self.source = self.runtime / "source"
        self.source.mkdir(parents=True)
        self.package = self.runtime / ".venv/lib/python3.13/site-packages/skillspector"
        self.package.mkdir(parents=True)
        self.executable = self.runtime / ".venv/bin/skillspector"
        self.executable.parent.mkdir()
        self.candidate = self.base / "invented-candidate"
        self.candidate.mkdir()
        (self.candidate / "SKILL.md").write_text("---\nname: invented-shapes\n---\nDescribe a circle.\n")
        package_source = self.source / "src/skillspector/__init__.py"
        package_source.parent.mkdir(parents=True)
        package_source.write_text("# Wholly invented scanner fixture.\n")
        (self.package / "__init__.py").write_bytes(package_source.read_bytes())
        (self.source / "uv.lock").write_text("# Invented dependency lock.\n")
        (self.runtime / "dependencies.uv.lock").write_bytes((self.source / "uv.lock").read_bytes())
        for command in (("init", "-q"), ("add", "."),
                        ("-c", "user.name=Synthetic Test", "-c", "user.email=invented@example.com",
                         "commit", "-qm", "Invented runtime fixture")):
            subprocess.run(["git", "-C", str(self.source), *command], check=True, capture_output=True)
        commit = subprocess.check_output(["git", "-C", str(self.source), "rev-parse", "HEAD"]).decode().strip()
        self.pin_patch = patch.object(gate, "COMMIT", commit)
        self.pin_patch.start()
        self.addCleanup(self.pin_patch.stop)
        self.env_patch = patch.dict(os.environ, {"STRONGHOLD_TOOLBOX_ROOT": str(self.toolbox),
                                               "OPENAI_API_KEY": "INVENTED_PRIVATE_VALUE",
                                               "SKILLSPECTOR_PROVIDER": "invented-provider",
                                               "PYTHONPATH": str(self.candidate)})
        self.env_patch.start()
        self.addCleanup(self.env_patch.stop)
        self.count = 0
        self.scanner()

    def scanner(self, report=None, action="", code=0, raw=None):
        report = copy.deepcopy(clean_report() if report is None else report)
        payload = ("print(" + repr(raw) + ")" if raw is not None else "print(json.dumps(report))")
        self.executable.write_text(f'''#!{sys.executable}
import json, os, pathlib, sys, time
if sys.argv[1:] == ["--version"]:
    print("SkillSpector v{gate.VERSION}")
    raise SystemExit(0)
root = pathlib.Path(__file__).parents[2]
snapshot = pathlib.Path(sys.argv[-1])
(root / "last-call.json").write_text(json.dumps({{"arguments": sys.argv[1:], "env": dict(os.environ), "cwd": os.getcwd()}}))
report = {report!r}
report["skill"] = {{"source": str(snapshot), "origin": {{"type": "directory", "source": str(snapshot)}}}}
report["components"] = [{{"path": p.relative_to(snapshot).as_posix(), "size_bytes": p.stat().st_size}} for p in snapshot.rglob("*") if p.is_file()]
{action}
{payload}
raise SystemExit({code})
''')
        self.executable.chmod(0o700)
        receipt = {"schema_version": 1, "tool": "skillspector", "version": gate.VERSION,
                   "source_commit": gate.COMMIT,
                   "executable_sha256": gate.digest(self.executable.read_bytes()),
                   "source_lock_sha256": gate.digest((self.source / "uv.lock").read_bytes()),
                   "dependency_lock_relative": "dependencies.uv.lock",
                   "dependency_lock_sha256": gate.digest((self.runtime / "dependencies.uv.lock").read_bytes()),
                   "installed_files": [{"source_relative": "source/src/skillspector/__init__.py",
                                        "installed_relative": ".venv/lib/python3.13/site-packages/skillspector/__init__.py",
                                        "sha256": gate.digest((self.package / "__init__.py").read_bytes())}]}
        (self.runtime / "runtime-receipt.json").write_text(json.dumps(receipt))

    def invoke(self, *extra, candidate=None, receipt=None):
        self.count += 1
        self.receipt = receipt or self.base / f"private-run-{self.count}"
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = gate.main([str(candidate or self.candidate), "--receipt-dir", str(self.receipt), *extra])
        return code, stdout.getvalue() + stderr.getvalue()

    def assert_blocked(self, *extra, **kwargs):
        code, text = self.invoke(*extra, **kwargs)
        self.assertEqual(code, 2, text)
        self.assertIn("BLOCKED", text)
        self.assertNotIn("INVENTED_PRIVATE_VALUE", text)
        return text

    def report_packet(self):
        report = clean_report()
        report["skill"] = {"source": str(self.candidate),
                           "origin": {"type": "directory", "source": str(self.candidate)}}
        report["components"] = [{"path": "SKILL.md", "size_bytes": (self.candidate / "SKILL.md").stat().st_size}]
        return report, gate.inventory(self.candidate)

    def test_valid_snapshot_fixed_arguments_private_receipts_and_clean_environment(self):
        code, text = self.invoke()
        self.assertEqual(code, 0, text)
        self.assertIn("No skill was installed", text)
        call = json.loads((self.runtime / "last-call.json").read_text())
        self.assertEqual(call["arguments"], [*gate.FLAGS, str(self.receipt / "candidate")])
        self.assertEqual(call["cwd"], str(self.receipt))
        self.assertNotIn("OPENAI_API_KEY", call["env"])
        self.assertNotIn("SKILLSPECTOR_PROVIDER", call["env"])
        self.assertNotIn("PYTHONPATH", call["env"])
        if "HOME" in os.environ:
            self.assertEqual(call["env"]["HOME"], os.environ["HOME"])
        self.assertEqual(stat.S_IMODE(self.receipt.stat().st_mode), 0o700)
        for name in ("manifest.json", "report.json", "decision.json"):
            self.assertEqual(stat.S_IMODE((self.receipt / name).stat().st_mode), 0o600)
        manifest = json.loads((self.receipt / "manifest.json").read_text())
        self.assertEqual(manifest["files"][0]["sha256"], gate.digest((self.candidate / "SKILL.md").read_bytes()))
        self.assertEqual(json.loads((self.receipt / "decision.json").read_text())["decision"], "pass")

    def test_caution_is_blocked_even_with_exit_zero(self):
        report = clean_report()
        report["risk_assessment"]["recommendation"] = "CAUTION"
        self.scanner(report)
        self.assertIn("recommendation", self.assert_blocked())

    def test_incomplete_and_caveated_reports_are_blocked(self):
        for change in ({"is_complete": False}, {"status": "complete_with_caveats"},
                       {"coverage_percent": 99}, {"ledger_exceptions": [{"reason": "invented"}]}):
            with self.subTest(change=change):
                report = clean_report()
                report["analysis_completeness"].update(change)
                self.scanner(report)
                self.assertIn("incomplete", self.assert_blocked())

    def test_coverage_counters_must_account_for_every_component(self):
        report, manifest = self.report_packet()
        mutations = [{"total_components": 0, "scanned_components": 0, "fully_inspected_files": 0},
                     {"total_components": 2, "scanned_components": 2, "fully_inspected_files": 2},
                     {"scanned_components": 0}, {"fully_inspected_files": 0}]
        for key in ("total_components", "scanned_components", "fully_inspected_files",
                    "partially_inspected_files", "entirely_uninspected_files"):
            mutations.extend({key: value} for value in (False, -1, 1.0, "1", None))
            candidate = copy.deepcopy(report)
            del candidate["analysis_completeness"][key]
            with self.subTest(missing=key), self.assertRaises(gate.Blocked):
                gate.check_report(candidate, self.candidate, manifest)
        for changes in mutations:
            candidate = copy.deepcopy(report)
            candidate["analysis_completeness"].update(changes)
            with self.subTest(changes=changes), self.assertRaises(gate.Blocked):
                gate.check_report(candidate, self.candidate, manifest)

    def test_analyzer_failure_cannot_hide_behind_a_complete_summary(self):
        report, manifest = self.report_packet()
        mutations = [{"status": "failed", "completed": 0, "failed": 1},
                     {"status": "degraded", "completed": 0, "partial": 1},
                     {"completed": 0, "skipped": 1}, {"completed": 0, "unaccounted": 1},
                     {"planned_work": 0}, {"planned_work": 0, "completed": 0},
                     {"status": "disabled", "planned_work": 0, "completed": 0,
                      "reason_code": "disabled_by_configuration"}]
        for key in ("planned_work", "completed", "partial", "skipped", "failed", "unaccounted"):
            mutations.extend({key: value} for value in (False, -1, None))
        for changes in mutations:
            candidate = copy.deepcopy(report)
            row = next(row for row in candidate["analysis_completeness"]["analyzer_statuses"]
                       if row["analyzer_id"] == "static_patterns_prompt_injection")
            row.update(changes)
            with self.subTest(changes=changes), self.assertRaises(gate.Blocked):
                gate.check_report(candidate, self.candidate, manifest)

    def test_analyzer_roster_cannot_be_missing_duplicated_or_unknown(self):
        report, manifest = self.report_packet()
        original = report["analysis_completeness"]["analyzer_statuses"]
        for statuses in (None, [], original[1:], original + [original[0]],
                         original + [{**original[0], "analyzer_id": "invented-analyzer"}]):
            candidate = copy.deepcopy(report)
            candidate["analysis_completeness"]["analyzer_statuses"] = statuses
            with self.subTest(kind=type(statuses).__name__), self.assertRaises(gate.Blocked):
                gate.check_report(candidate, self.candidate, manifest)
        del report["analysis_completeness"]["analyzer_statuses"]
        with self.assertRaises(gate.Blocked):
            gate.check_report(report, self.candidate, manifest)

    def test_references_must_be_resolved_and_inspected_or_explicitly_nonlocal(self):
        report, manifest = self.report_packet()
        reference = {"source_path": "SKILL.md", "target_path": "SKILL.md",
                     "status": "resolved", "disposition": "analyzed"}
        for valid in (reference, {**reference, "status": "rejected", "disposition": "out_of_scope",
                                 "target_path": None}):
            report["analysis_completeness"]["references"] = [valid]
            gate.check_report(report, self.candidate, manifest)
        for changes in ({"status": "missing", "disposition": "partial", "target_path": None},
                        {"status": "ambiguous", "disposition": "partial"},
                        {"status": "uninspected", "disposition": "partial"},
                        {"disposition": "partial"}, {"disposition": "failed"},
                        {"target_path": "uninspected.py"}, {"source_path": "outside.md"},
                        {"status": "rejected", "disposition": "out_of_scope"}):
            report["analysis_completeness"]["references"] = [{**reference, **changes}]
            with self.subTest(changes=changes), self.assertRaises(gate.Blocked):
                gate.check_report(report, self.candidate, manifest)

    def test_finding_counters_cannot_contradict_empty_findings(self):
        report, manifest = self.report_packet()
        for key in ("findings_before_filtering", "findings_after_filtering"):
            for value in (1, -1, False, None):
                candidate = copy.deepcopy(report)
                candidate["analysis_completeness"][key] = value
                with self.subTest(counter=key, value=value), self.assertRaises(gate.Blocked):
                    gate.check_report(candidate, self.candidate, manifest)

    def test_active_and_suppressed_findings_are_blocked(self):
        for change in ({"issues": [{"message": "invented"}]}, {"suppressed_count": 1},
                       {"suppressed": [{"message": "invented"}]}):
            with self.subTest(change=change):
                report = clean_report()
                report.update(change)
                self.scanner(report)
                self.assert_blocked()

    def test_missing_required_report_fields_and_wrong_static_scope_are_blocked(self):
        for key in ("execution_successful", "analysis_completeness", "metadata", "issues", "suppressed_count"):
            with self.subTest(missing=key):
                report = clean_report()
                del report[key]
                self.scanner(report)
                self.assert_blocked()
        report = clean_report()
        report["metadata"]["llm_requested"] = True
        self.scanner(report)
        self.assertIn("static", self.assert_blocked())

    def test_bad_exit_blocks_valid_safe_report(self):
        for code in (1, 2, 7):
            with self.subTest(code=code):
                self.scanner(code=code)
                self.assertIn("status", self.assert_blocked())

    def test_malformed_duplicate_and_nonfinite_json_fail_without_echo(self):
        for raw in ("INVENTED_PRIVATE_VALUE", '{"a":1,"a":2}', '{"a":NaN}', '[]'):
            with self.subTest(raw_kind=raw[:1]):
                self.scanner(raw=raw, action='sys.stderr.write("INVENTED_PRIVATE_VALUE")')
                self.assertIn("JSON", self.assert_blocked())

    def test_missing_runtime_and_wrong_pin_do_not_run_scanner(self):
        self.executable.unlink()
        self.assert_blocked()
        self.scanner()
        path = self.runtime / "runtime-receipt.json"
        receipt = json.loads(path.read_text())
        receipt["source_commit"] = "0" * 40
        path.write_text(json.dumps(receipt))
        self.assertIn("pin", self.assert_blocked())
        self.assertFalse((self.runtime / "last-call.json").exists())

    def test_installed_source_executable_or_inventory_drift_is_rejected(self):
        for target in (self.package / "__init__.py", self.executable, self.package / "extra.py"):
            with self.subTest(target=target.name):
                old = target.read_bytes() if target.exists() else None
                target.write_text("# Invented unverified change.\n")
                self.assert_blocked()
                if old is None:
                    target.unlink()
                else:
                    target.write_bytes(old)
        self.assertFalse((self.runtime / "last-call.json").exists())

    def test_snapshot_mutation_and_unrelated_report_are_blocked(self):
        for action in ('(snapshot / "SKILL.md").write_text("invented replacement")',
                       'report["skill"]["source"] = "/invented/unrelated"',
                       'report["components"][0]["size_bytes"] += 1',
                       'report["components"] = []'):
            with self.subTest(action=action[:20]):
                self.scanner(action=action)
                self.assert_blocked()

    def test_timeout_and_output_bounds_fail_closed(self):
        self.scanner(action="time.sleep(3)")
        start = time.monotonic()
        with patch.object(gate, "SCAN_SECONDS", 0.15):
            self.assertIn("timed out", self.assert_blocked())
        self.assertLess(time.monotonic() - start, 2)
        self.scanner(action='sys.stdout.write("x" * 2000001)')
        self.assertIn("byte limit", self.assert_blocked())
        self.scanner(action='sys.stderr.write("x" * 64001)')
        self.assertIn("byte limit", self.assert_blocked())

    def test_symlink_fifo_and_nested_skill_are_rejected(self):
        link = self.candidate / "linked.md"
        link.symlink_to(self.source / "uv.lock")
        self.assertIn("symlink", self.assert_blocked())
        link.unlink()
        fifo = self.candidate / "invented-pipe"
        os.mkfifo(fifo)
        self.assertIn("special", self.assert_blocked())
        fifo.unlink()
        (self.candidate / "nested").mkdir()
        (self.candidate / "nested/SKILL.md").write_text("Invented second skill.")
        self.assertIn("exactly one", self.assert_blocked())

    def test_file_entry_and_total_byte_limits_are_enforced(self):
        for name, value in (("MAX_FILE_BYTES", 10), ("MAX_ENTRIES", 0), ("MAX_FILES", 0),
                            ("MAX_TOTAL_BYTES", 1)):
            with self.subTest(limit=name), patch.object(gate, name, value):
                self.assertIn("limit", self.assert_blocked())

    def test_receipt_cannot_replace_existing_or_overlap_candidate_or_public_checkout(self):
        existing = self.base / "existing"
        existing.mkdir()
        (existing / "keep.txt").write_text("Invented preserved work.")
        self.assert_blocked(receipt=existing)
        self.assertEqual((existing / "keep.txt").read_text(), "Invented preserved work.")
        self.assert_blocked(receipt=self.candidate / "receipt")
        public = self.base / "public"
        public.mkdir()
        with patch.object(gate, "PROJECT", public):
            self.assert_blocked(receipt=public / "receipt")
        self.assertFalse((public / "receipt").exists())

    def test_no_arbitrary_scanner_flags_or_argument_echo(self):
        self.assert_blocked("--provider", "INVENTED_PRIVATE_VALUE")
        self.assertFalse((self.runtime / "last-call.json").exists())
        self.assertFalse(self.receipt.exists())


if __name__ == "__main__":
    unittest.main()

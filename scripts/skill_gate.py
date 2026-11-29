"""Check one local skill snapshot with pinned static analysis; never install it."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import selectors
import signal
import stat
import subprocess
import sys
import time


PROJECT = Path(__file__).resolve().parents[1]
VERSION = "2.13.7"
COMMIT = "c323ad4c43e3c8f2de051572cc25b2711d11e648"
MAX_FILES = 256
MAX_ENTRIES = 512
MAX_FILE_BYTES = 1_000_000
MAX_TOTAL_BYTES = 8_000_000
MAX_REPORT_BYTES = 2_000_000
SCAN_SECONDS = 120
FLAGS = ("scan", "--no-llm", "--format", "json", "--fail-on-findings",
         "--fail-on-incomplete", "--min-coverage", "100", "--")
# Report-producing analyzers in the pinned release; structured_skill_roles is
# report-only and does not emit a ledger status. Re-review this contract on upgrade.
SEMANTIC_ANALYZERS = frozenset(("meta_analyzer", "semantic_developer_intent",
                                "semantic_quality_policy", "semantic_security_discovery"))
REQUIRED_ANALYZERS = SEMANTIC_ANALYZERS | frozenset("""
artifact_integrity behavioral_ast behavioral_taint_tracking bundled_execution_surface
mcp_least_privilege mcp_rug_pull mcp_tool_poisoning static_yara
static_patterns_agent_snooping static_patterns_anti_refusal static_patterns_data_exfiltration
static_patterns_deserialization static_patterns_excessive_agency static_patterns_harmful_content
static_patterns_memory_poisoning static_patterns_output_handling static_patterns_privilege_escalation
static_patterns_prompt_injection static_patterns_rogue_agent static_patterns_ssrf
static_patterns_supply_chain static_patterns_system_prompt_leakage static_patterns_tool_misuse
""".split())


class Blocked(Exception):
    """Messages are fixed local categories, never upstream error text."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Blocked("invalid intake arguments; use --help")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def no_links(path):
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise Blocked("symlink paths are not accepted")


def read_regular(path, limit=MAX_REPORT_BYTES):
    no_links(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise Blocked("input is not a bounded regular file")
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise Blocked("input exceeds the byte limit")
    return raw


def parse_json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError
            result[key] = value
        return result

    def invalid(value):
        raise ValueError

    try:
        result = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)
        if not isinstance(result, dict):
            raise ValueError
        return result
    except (ValueError, UnicodeError, RecursionError):
        raise Blocked("invalid scanner or runtime JSON") from None


def private_write(path, raw):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)


def clean_environment(run_dir, executable):
    env = {"PATH": str(executable.parent) + os.pathsep + os.defpath,
           "LANG": "C.UTF-8", "PYTHONNOUSERSITE": "1", "PYTHONSAFEPATH": "1",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": str(run_dir / "python-cache"),
           "TMPDIR": str(run_dir / "tmp"), "SKILLSPECTOR_LOG_LEVEL": "ERROR",
           "LANGSMITH_TRACING": "false", "LANGCHAIN_TRACING_V2": "false",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_OPTIONAL_LOCKS": "0"}
    if "HOME" in os.environ:
        env["HOME"] = os.environ["HOME"]
    return env


def run_bounded(command, cwd, env, timeout, output_limit=MAX_REPORT_BYTES):
    """Bound both pipes while reading; kill the process group on failure/timeout."""
    process = subprocess.Popen(command, cwd=cwd, env=env, shell=False,
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True)
    output = bytearray()
    stderr_size = 0
    deadline = time.monotonic() + timeout
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ, "stdout")
            selector.register(process.stderr, selectors.EVENT_READ, "stderr")
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise Blocked("scanner process timed out")
                for key, _ in selector.select(min(remaining, 0.1)):
                    chunk = os.read(key.fd, 65536)
                    if not chunk:
                        selector.unregister(key.fileobj)
                    elif key.data == "stdout":
                        output.extend(chunk)
                        if len(output) > output_limit:
                            raise Blocked("scanner output exceeded the byte limit")
                    else:
                        stderr_size += len(chunk)
                        if stderr_size > 64_000:
                            raise Blocked("scanner diagnostics exceeded the byte limit")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise Blocked("scanner process timed out")
            code = process.wait(timeout=remaining)
        return code, bytes(output)
    except (BaseException, subprocess.TimeoutExpired):
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        raise
    finally:
        process.stdout.close()
        process.stderr.close()


def runtime_path(root, relative):
    if (not isinstance(relative, str) or "\\" in relative or
            PurePosixPath(relative).is_absolute() or ".." in PurePosixPath(relative).parts):
        raise Blocked("runtime receipt has an invalid path")
    path = root / relative
    no_links(path)
    return path


def verify_runtime(root, run_dir):
    """The local receipt is provisioning evidence, not a publisher signature."""
    no_links(root)
    receipt_raw = read_regular(root / "runtime-receipt.json")
    receipt = parse_json(receipt_raw)
    if (receipt.get("schema_version") != 1 or receipt.get("tool") != "skillspector"
            or receipt.get("version") != VERSION or receipt.get("source_commit") != COMMIT):
        raise Blocked("scanner runtime pin does not match")
    executable = root / ".venv/bin/skillspector"
    if digest(read_regular(executable)) != receipt.get("executable_sha256"):
        raise Blocked("scanner executable differs from the provisioned runtime")
    env = clean_environment(run_dir, executable)
    git = ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=" + os.devnull,
           "-C", str(root / "source")]
    code, head = run_bounded(git + ["rev-parse", "HEAD"], run_dir, env, 10, 4096)
    if code != 0 or head.strip() != COMMIT.encode("ascii"):
        raise Blocked("scanner source revision does not match")
    code, changed = run_bounded(git + ["status", "--porcelain", "--untracked-files=all"],
                                run_dir, env, 10, 64_000)
    if code != 0 or changed:
        raise Blocked("scanner source has unverified changes")
    for path, expected in ((root / "source/uv.lock", receipt.get("source_lock_sha256")),
                           (runtime_path(root, receipt.get("dependency_lock_relative")),
                            receipt.get("dependency_lock_sha256"))):
        if digest(read_regular(path, 8_000_000)) != expected:
            raise Blocked("scanner dependency lock differs")
    entries = receipt.get("installed_files")
    if not isinstance(entries, list) or not 1 <= len(entries) <= 1000:
        raise Blocked("scanner installed-file evidence is missing")
    seen, package_roots = set(), set()
    for item in entries:
        if not isinstance(item, dict):
            raise Blocked("scanner installed-file evidence is invalid")
        source = runtime_path(root, item.get("source_relative"))
        installed = runtime_path(root, item.get("installed_relative"))
        relative = item["installed_relative"]
        match = re.fullmatch(r"(\.venv/lib/python\d+\.\d+/site-packages/skillspector)/(.+)", relative)
        if not match or relative in seen or not item["source_relative"].startswith("source/src/skillspector/"):
            raise Blocked("scanner installed-file evidence is invalid")
        seen.add(relative)
        package_roots.add(root / match[1])
        expected = item.get("sha256")
        if digest(read_regular(source)) != expected or digest(read_regular(installed)) != expected:
            raise Blocked("scanner installed files differ from pinned source")
    if len(package_roots) != 1:
        raise Blocked("scanner package scope is ambiguous")
    actual = set()
    for path in next(iter(package_roots)).rglob("*"):
        if "__pycache__" in path.parts:
            continue  # The child uses a separate fresh cache prefix; these are not imported.
        no_links(path)
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
    if actual != seen:
        raise Blocked("scanner installed package inventory differs")
    code, version = run_bounded([str(executable), "--version"], run_dir, env, 15, 4096)
    if code != 0 or version.strip() != f"SkillSpector v{VERSION}".encode():
        raise Blocked("scanner reported version does not match")
    return executable, env, digest(receipt_raw)


def inventory(root, destination=None):
    """Read via directory descriptors, rejecting links/special files before opening."""
    no_links(root)
    files, directories = [], []
    total = 0
    entries = 0

    def walk(fd, relative, depth):
        nonlocal total, entries
        if depth > 12:
            raise Blocked("candidate exceeds the directory-depth limit")
        names = []
        with os.scandir(fd) as contents:
            for entry in contents:
                entries += 1
                if entries > MAX_ENTRIES:
                    raise Blocked("candidate exceeds the entry limit")
                names.append(entry.name)
        for name in sorted(names):
            rel = relative / name
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if stat.S_ISDIR(info.st_mode):
                directories.append(rel.as_posix())
                if destination is not None:
                    (destination / rel).mkdir(mode=0o700)
                child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                try:
                    walk(child, rel, depth + 1)
                finally:
                    os.close(child)
            elif stat.S_ISREG(info.st_mode):
                if len(files) >= MAX_FILES or info.st_size > MAX_FILE_BYTES:
                    raise Blocked("candidate exceeds the file limit")
                child = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
                with os.fdopen(child, "rb") as stream:
                    before = os.fstat(stream.fileno())
                    if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_FILE_BYTES:
                        raise Blocked("candidate changed while reading")
                    raw = stream.read(MAX_FILE_BYTES + 1)
                    after = os.fstat(stream.fileno())
                if (len(raw) > MAX_FILE_BYTES or before.st_size != len(raw)
                        or (before.st_size, before.st_mtime_ns, before.st_ctime_ns) !=
                        (after.st_size, after.st_mtime_ns, after.st_ctime_ns)):
                    raise Blocked("candidate changed while reading")
                total += len(raw)
                if total > MAX_TOTAL_BYTES:
                    raise Blocked("candidate exceeds the total-byte limit")
                executable = bool(before.st_mode & 0o111)
                files.append({"path": rel.as_posix(), "bytes": len(raw),
                              "sha256": digest(raw), "executable": executable})
                if destination is not None:
                    private_write(destination / rel, raw)
                    if executable:
                        (destination / rel).chmod(0o700)
            else:
                raise Blocked("candidate contains a symlink or special file")

    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        walk(fd, Path(), 0)
    finally:
        os.close(fd)
    manifests = [item["path"] for item in files if Path(item["path"]).name.lower() == "skill.md"]
    if manifests not in (["SKILL.md"], ["skill.md"]):
        raise Blocked("candidate must contain exactly one root SKILL.md")
    return {"files": files, "directories": directories}


def check_analysis_evidence(completeness, component_paths):
    """Reconcile the detailed ledger with its summary instead of trusting a verdict."""
    count_names = ("total_components", "scanned_components", "fully_inspected_files",
                   "partially_inspected_files", "entirely_uninspected_files")
    if any(type(completeness.get(key)) is not int or completeness[key] < 0 for key in count_names):
        raise Blocked("scanner coverage counters are missing or invalid")
    total, scanned, full, partial, uninspected = (completeness[key] for key in count_names)
    if (total != len(component_paths) or total == 0 or scanned != full
            or total != full + partial + uninspected or full != total):
        raise Blocked("scanner coverage counters contradict the copied scope")
    for key in ("findings_before_filtering", "findings_after_filtering"):
        if key in completeness and (type(completeness[key]) is not int or completeness[key] != 0):
            raise Blocked("scanner finding counters contradict the clean report")

    statuses = completeness.get("analyzer_statuses")
    if not isinstance(statuses, list):
        raise Blocked("scanner analyzer evidence is missing")
    seen = set()
    work_names = ("planned_work", "completed", "partial", "skipped", "failed", "unaccounted")
    for row in statuses:
        if not isinstance(row, dict):
            raise Blocked("scanner analyzer evidence is invalid")
        analyzer = row.get("analyzer_id")
        if (not isinstance(analyzer, str) or analyzer in seen
                or analyzer not in REQUIRED_ANALYZERS | {"reference_coverage"}
                or any(type(row.get(key)) is not int or row[key] < 0 for key in work_names)):
            raise Blocked("scanner analyzer identity or work counters are invalid")
        seen.add(analyzer)
        planned, completed, *unfinished = (row[key] for key in work_names)
        status = row.get("status")
        if any(unfinished) or planned != completed:
            raise Blocked("scanner analyzer work is incomplete or contradictory")
        if status == "completed":
            if planned == 0 or analyzer in SEMANTIC_ANALYZERS:
                raise Blocked("scanner analyzer completion contradicts static scope")
        elif status == "not_applicable":
            if planned != 0 or row.get("reason_code") != "no_applicable_files":
                raise Blocked("scanner analyzer applicability evidence is invalid")
        elif status == "disabled":
            if (analyzer not in SEMANTIC_ANALYZERS or planned != 0
                    or row.get("reason_code") != "disabled_by_configuration"):
                raise Blocked("scanner unexpectedly disabled an analyzer")
        else:
            raise Blocked("scanner analyzer did not finish successfully")
    if not REQUIRED_ANALYZERS <= seen:
        raise Blocked("scanner analyzer roster is incomplete")

    references = completeness.get("references", [])
    if not isinstance(references, list):
        raise Blocked("scanner reference evidence is invalid")
    for reference in references:
        if (not isinstance(reference, dict) or not isinstance(reference.get("source_path"), str)
                or reference["source_path"] not in component_paths):
            raise Blocked("scanner reference source is outside the copied scope")
        status, disposition = reference.get("status"), reference.get("disposition")
        target = reference.get("target_path")
        if status == "resolved" and disposition == "analyzed":
            if not isinstance(target, str) or target not in component_paths:
                raise Blocked("scanner reference target was not inspected")
        elif status == "rejected" and disposition == "out_of_scope" and target is None:
            continue  # Nonlocal strings rejected by the resolver promise no local artifact.
        else:
            raise Blocked("scanner reference remains unresolved or partly inspected")


def check_report(report, snapshot, manifest):
    skill = report.get("skill")
    if (not isinstance(skill, dict) or skill.get("source") != str(snapshot)
            or skill.get("origin") != {"type": "directory", "source": str(snapshot)}):
        raise Blocked("scanner report does not identify this snapshot")
    completeness = report.get("analysis_completeness", {})
    risk = report.get("risk_assessment", {})
    metadata = report.get("metadata", {})
    if not all(isinstance(value, dict) for value in (completeness, risk, metadata)):
        raise Blocked("scanner report has invalid required fields")
    if (report.get("execution_successful") is not True or completeness.get("execution_successful") is not True
            or completeness.get("is_complete") is not True or completeness.get("status") != "complete"
            or type(completeness.get("coverage_percent")) not in (int, float)
            or completeness["coverage_percent"] != 100
            or type(completeness.get("partially_inspected_files")) is not int
            or type(completeness.get("entirely_uninspected_files")) is not int
            or completeness.get("partially_inspected_files") != 0
            or completeness.get("entirely_uninspected_files") != 0
            or any(completeness.get(key) != [] for key in ("ledger_exceptions", "scope_exclusions", "limitations"))
            or completeness.get("warnings", []) != []):
        raise Blocked("scanner analysis is failed, incomplete or caveated")
    if (metadata.get("skillspector_version") != VERSION or metadata.get("llm_requested") is not False
            or metadata.get("inference_usage") != [] or metadata.get("llm_available") is not False):
        raise Blocked("scanner did not confirm the requested static scope")
    if (risk.get("recommendation") != "SAFE" or type(risk.get("score")) is not int or risk.get("score") != 0
            or risk.get("max_issue_severity") != "NONE" or report.get("issues") != []
            or type(report.get("suppressed_count")) is not int or report["suppressed_count"] != 0
            or report.get("suppressed") != []):
        raise Blocked("scanner findings or recommendation block intake")
    components = report.get("components")
    if not isinstance(components, list) or not all(isinstance(item, dict) for item in components):
        raise Blocked("scanner component inventory is missing")
    component_paths = set()
    for item in components:
        path = item.get("path")
        if (not isinstance(path, str) or not path or path in component_paths
                or type(item.get("size_bytes")) is not int or item["size_bytes"] < 0):
            raise Blocked("scanner component inventory is invalid")
        component_paths.add(path)
    for copied in manifest["files"]:
        matching = [item for item in components if item.get("path") == copied["path"]]
        if (len(matching) != 1 or type(matching[0].get("size_bytes")) is not int
                or matching[0]["size_bytes"] != copied["bytes"]):
            raise Blocked("scanner report does not cover every copied file")
    check_analysis_evidence(completeness, component_paths)


def main(argv=None):
    run_dir = None
    record = {"schema_version": 1, "tool": "skillspector", "version": VERSION,
              "source_commit": COMMIT, "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "static intake of the retained snapshot only; no candidate installed",
              "decision": "blocked"}
    try:
        parser = Parser(description=__doc__)
        parser.add_argument("candidate", type=Path, help="one explicit local SKILL.md-rooted directory")
        parser.add_argument("--receipt-dir", required=True, type=Path,
                            help="new private directory outside this checkout; parent must exist")
        args = parser.parse_args(argv)
        candidate = Path(os.path.abspath(args.candidate))
        proposed = Path(os.path.abspath(args.receipt_dir))
        no_links(candidate)
        no_links(proposed)
        if (proposed.is_relative_to(PROJECT) or proposed.is_relative_to(candidate)
                or candidate.is_relative_to(proposed)):
            raise Blocked("receipt and candidate paths must be separate and outside publication")
        proposed.mkdir(mode=0o700)
        run_dir = proposed
        (run_dir / "tmp").mkdir(mode=0o700)
        toolbox = Path(os.environ.get("STRONGHOLD_TOOLBOX_ROOT", PROJECT.parent / "toolbox")).absolute()
        executable, env, runtime_hash = verify_runtime(toolbox / "skillspector", run_dir)
        record["runtime_receipt_sha256"] = runtime_hash
        snapshot = run_dir / "candidate"
        snapshot.mkdir(mode=0o700)
        manifest = inventory(candidate, snapshot)
        if inventory(candidate) != manifest or inventory(snapshot) != manifest:
            raise Blocked("candidate changed during snapshot creation")
        manifest_raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
        record["candidate_tree_sha256"] = digest(manifest_raw)
        private_write(run_dir / "manifest.json", manifest_raw)
        code, raw = run_bounded([str(executable), *FLAGS, str(snapshot)], run_dir, env, SCAN_SECONDS)
        record["scanner_exit"] = code
        record["scanner_report_sha256"] = digest(raw)
        if inventory(snapshot) != manifest:
            raise Blocked("candidate snapshot changed during analysis")
        report = parse_json(raw)
        private_write(run_dir / "report.json", raw)
        if code != 0:
            raise Blocked("scanner returned a blocking or error status")
        check_report(report, snapshot, manifest)
        record["decision"] = "pass"
        record["reason"] = "complete static SAFE report with no active or suppressed findings"
    except (Blocked, OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        record["reason"] = str(error) if isinstance(error, Blocked) else "intake could not be verified"
    if run_dir is not None:
        try:
            private_write(run_dir / "decision.json", json.dumps(record, indent=2).encode())
        except OSError:
            record["decision"] = "blocked"
            record["reason"] = "private decision receipt could not be written"
    if record["decision"] == "pass":
        print("PASS: retained snapshot met the static intake policy. No skill was installed.")
        return 0
    print("BLOCKED: " + record["reason"] + ". No skill was installed.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

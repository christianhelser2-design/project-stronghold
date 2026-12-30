# Automatic scoped security audit

For authorized repository or hosted-site work, the assistant owns the audit.
Run current repository checks at the start and before handoff; collect private
observations for affected sites before changing them, then recheck after any
authorized publication. Establish the first baseline for all targets selected in
the private operating record. Subsequent tasks check affected targets. Ordinary
lesson drafting does not send site requests. The owner does not need to run a
command or press a button.

This route adds no scheduler, active classroom agent, hosted dashboard or public
scan service. Future tasks must load these instructions; saved instructions do
not by themselves start an unattended process or enforce a deployment gate.

## Collect current evidence

1. Run the existing public validator and regression suite. Record the exact
   source revision and whether current and staged candidate-file checks passed.
   The validator is heuristic: it does not audit Git history, identify every
   secret or establish that private prose is safe to publish.
2. For each explicitly selected private Site, obtain current metadata through
   the supported read-only Sites tools. Compare the exact approved owner identity
   and complete access policy, including editors, groups and external visitors.
   Preserve the approved audience. Record a status observation, not account IDs
   or credentials. An owner-only platform policy does not prove every application
   route enforces record-level authorization.
3. Bind observations to the exact source commit or saved/published Site version
   inspected. A saved version alone is not a successful deployment receipt.
   Recheck the actual publication after deploying. Failed or unavailable access,
   mismatched revisions and observations older than 24 hours remain unverified.
4. Use `scripts/security_http.py` only with an explicit HTTPS origin and known
   read-only paths. Its observer permits at most five requests per site, ten
   seconds per request and one mebibyte per response. Real requests run in a
   cancellable worker so the deadline covers connection setup and reading, not
   just socket inactivity. The private audit utilities target Linux/POSIX; the
   observer fails closed without network activity when `fork` is unavailable.
   Injected openers are synthetic test transports, not production observers.
   It does not crawl, submit
   forms, attempt logins, inject test payloads or call write endpoints. It refuses
   redirects to another origin. Keep any supported service token in memory and
   send it only to its matching Site. Do not substitute service access for
   testing a real user's authorization or connected-app consent.

Capture only the observer's fixed status fields, request count, reason code and
time. Never retain response bodies, authorization headers, cookie values,
suspected secret values or raw network exceptions in the snapshot or report.
Absent cookies and missing optional headers are unresolved observations, rather
than evidence that session handling is secure or that a vulnerability exists.

## Internal report interface

The assistant supplies explicit private paths to the internal formatter:

```text
python3 scripts/security_audit.py --input <private-snapshot.json> --out <private-report.json> --require-clear
```

Both paths must be outside this resolved checkout. The tool refuses symlink
components, input overwrite, oversized input and duplicate JSON keys, and writes
new reports with restrictive permissions. Supply a new report path on each run.
Choose a private task-workspace destination; do not treat a documentation example
as an existing approved storage location. Never add real snapshots, operational
URLs, Site IDs, reports or credentials to this repository or CI artifacts.

The version-1 snapshot has a `targets` list. Each target has a safe `alias`,
`kind` (`repository` or `site`), exact `revision`, UTC `checked_at` and
`observations`. Each observation also carries its own `revision` and UTC
`checked_at`; retain the observation's actual provenance instead of relabeling
old evidence with a new date or revision. Public-hygiene observations describe
`current_and_staged` scope. Access-policy observations record the actual
comparison result. HTTP observations use only the observer's sanitized fields
plus revision. The module's validation functions define the complete contract;
tests contain wholly invented examples.

The report keeps all 20 controls individually visible as an unresolved catalog
alongside narrower `automatic_checks` with `pass`, `fail` or `unverified` status.
Its sanitized `observations` retain each actual check time, revision, status,
request count and fixed reason code. A pass covers only its stated criterion and
sample. An evidenced `not_applicable` decision belongs in the existing resource
review; the observer does not guess applicability from an HTTP response.
History cleanup, database RLS, password storage, encryption, authenticated record
access, input handling and dependency health require their actual source/config
or test evidence; the HTTP observer does not establish those protections.
Use platform-managed identity where applicable instead of adding a second
password/session stack. Unknown architecture is not a non-applicability reason.

The report's `required_check_ids` and `blocker_count` distinguish the narrow
required baseline from unsupported catalog controls. Confirmed failures and missing required evidence block the
affected handoff; unrelated unresolved controls stay explicit follow-ups.
`--require-clear` returns 1 for those blockers, not merely because a report was
generated. Return 0 means a report was produced; return 2 means invalid input,
an unsafe destination or an execution failure. All console output is value-free.
Report generation is neither a comprehensive approval nor permission to publish.

Merge security evidence into the existing resource review's privacy checks.
Keep its other domains and independent review requirements intact. Reuse the
existing private case for findings, owner, next action and correction evidence.
Do not create a second tracker or copy private findings into the public record.

## Offline CI and verification

The existing push/PR workflow runs the public validator and full unittest suite.
Tests exercise synthetic transports and invented snapshots only. CI has no
private target configuration, credentials, site requests or report upload.
Repository rules still need separate host configuration if checks must be
mandatory for merges; this workflow does not enforce a private deployment gate.

The regression suite covers schema bounds, duplicate keys, stale/mismatched
evidence, unresolved controls, redaction, private path constraints, exit codes,
request budgets, timeouts, response limits and exact-origin credential handling.
After changes, inspect the complete staged diff and obtain the existing bounded
independent review before publishing a review branch.

The baseline is inspired by a short web-security checklist and grounded in the
[OWASP verification standard](https://asvs.owasp.org/) and
[testing guide](https://owasp.org/www-project-web-security-testing-guide/latest/2-Introduction).
This limited audit is not an ASVS certification or proof that an app is secure.

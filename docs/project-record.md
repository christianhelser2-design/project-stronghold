# Stronghold starter: scope and implementation record

## Objective and acceptance

Build one small public foundation for repeatable K–8 lesson preparation and
classroom organization. Keep current lessons and school records in their approved
private systems. This repository holds reusable methods and wholly invented examples.

Done means: readable instructions, two bounded draft-only agent templates, safe
configuration examples, a local validator with negative tests, and a GitHub workflow.
Publication and hosted test results must be verified separately from local tests.

## Design

- Python 3.11+ standard library; no package install, model subscription or API key.
- Markdown prompts are usable manually. JSON profiles describe future agents;
  they do not launch anything or grant permission.
- One source for each prompt; agent profiles point to it instead of copying it.
- Local and hosted checks use the same two commands:
  `python3 scripts/validate.py` and `python3 -m unittest discover -s tests -v`.
- Simple Python functions, descriptive names, four-space indentation. Errors name
  a file and problem category, never echo a suspected secret or record.
- No app build, deployment, database, external integration or telemetry in scope.

## Work plan and owners

This is the public development record for this starter, not a replacement for
private Stronghold operational tracking. Owners below are responsibilities,
not claims that staff or background agents are running.

| Milestone | Owner | Depends on | Success measure | Status |
| --- | --- | --- | --- | --- |
| Scope and privacy boundary | Maintainer | Repository access | Public/private split documented | Defined |
| Prompts, profiles, examples | Implementer | Scope | Two complete manual-use paths | Implemented |
| Validation and regression tests | Implementer | Examples | Good input passes; unsafe/broken fixtures fail | Locally verified |
| Repository publication | Maintainer | Local review and passing tests | Exact published files verified | Published in PR #1; hosted checks passed |

Target: this starter task. No classroom date or ongoing maintenance commitment is
assigned. Work order: finish one milestone, verify it, then continue.

## Test scope

Use disposable, fictional fixtures for invalid JSON, missing fields, broken prompt
references, unsafe settings, credential-like strings, private links, symlinks,
and accidentally tracked private files. Review prose for identifying context;
pattern matching cannot prove that prose is anonymous. Test the actual GitHub
workflow after publication when available.

## Boundaries and next milestone

Always preserve original work, use synthetic fixtures, inspect staged diffs and
record actual results. Obtain specific authorization before sending messages,
changing grades, spending money, adding sensitive integrations or scheduling work.
Never place private records, credentials or exported school documents here.

Initial milestone: try the lesson-readiness prompt with one invented lesson;
that trial is recorded in the dated entries below. Use the latest dated entry
for the current next action. A real classroom pilot requires
verified current pacing, materials, access and teacher review in approved private
storage. Its timing is not scheduled.

Defer model runtimes, automatic messages, grading, workbook imports, app/campus
rebuilds and extra departments. Integration access, district storage approval and
runtime choices are unresolved; this starter does not settle them.

## Local verification receipt — 2026-10-18

- Environment: Linux, Python 3.12.14, Git; no third-party Python dependencies.
- Starter validation passed; 20 behavior tests passed, including CLI failure status,
  forced private-file staging, duplicate JSON keys and links to ignored local files.
- The ignored-file link test failed before its fix, then passed after publication
  membership was checked. Negative fixtures are generated only in temporary folders.
- Reviewed source, examples, docs and workflow for scope and private content;
  checked whitespace with `git diff --cached --check`. No private workbook was imported.
- This is author review and local execution, not an independent security audit,
  an AI output evaluation, a classroom trial or hosted CI evidence.
- Hosted publication and validation are recorded below.
- Repository rulesets were empty when inspected. Required-check enforcement and
  branch protection are not configured by this starter.

## Publication receipt — 2026-10-18

- Candidate commit: `d396aeae319c314647d9fc8b3192b5cfd128aeab`.
- All 17 remote file paths, modes and Git blob hashes matched the tested local files.
- Both push and pull-request workflows completed successfully. The hosted job
  passed Python-version verification, starter validation and the behavior tests.
- [Verified pull-request run](https://github.com/christianhelser2-design/project-stronghold/actions/runs/39157489262).
- This receipt is a documentation-only follow-up to that tested candidate.
  [Pull request #1](https://github.com/christianhelser2-design/project-stronghold/pull/1)
  holds the final merge state; [Actions](https://github.com/christianhelser2-design/project-stronghold/actions)
  holds subsequent checks. Do not treat the earlier run as a test of later edits.

The remaining configuration is agent/runtime selection and enforcement, approved
private-source access, any intentionally scheduled work, and mandatory branch checks.
No schedule, integration, classroom application or live agent was created.

## Supervised public research trial — 2026-10-21

The existing lesson-readiness prompt now has an optional, one-question public
source check for visual references, standards and material facts. The working guide
specifies a manual Firecrawl-assisted path: publisher search, direct page check,
dated claim, unresolved condition and teacher decision. No API key, runtime, agent
tool permission, account integration or recurring monitor was added.

One-time live checks of [The Met's image FAQ](https://www.metmuseum.org/policies/frequently-asked-questions-image-and-data-resources),
its [individual Hokusai object record](https://collectionapi.metmuseum.org/public/collection/v1/objects/45434),
and [NAEF's grant page](https://www.arteducators.org/events-and-opportunities/naef-grants/)
showed why broad search snippets need object-level rights and current-cycle checks.
The object record explicitly reported `isPublicDomain: true` and a `primaryImage`;
the public collection page's extracted text alone did not expose that specific flag.
A separate [fullscreen API page](https://developer.mozilla.org/en-US/docs/Web/API/Element/requestFullscreen)
surfaced transient user activation, iframe permission and rejected promises as
debugging leads; the [dedicated policy page](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy/fullscreen)
clarified that `fullscreen` has a default `self` allowlist. There is no camera app
in this repository, so these are research leads, not a tested repair.

Manual synthetic trial: using `examples/lesson.synthetic.json`, a draft labeled
readiness **needs preparation** because stock, class size and current pacing are
unknown. It proposed a 40-minute flow (entry 4, demonstration 5, making 21,
checkpoint 4, cleanup 6), left the standard unverified, and named a teacher-drawn
curved-line example as a fallback. The candidate Hokusai reference was tied to
the dated individual object record's `isPublicDomain` flag; no image was copied
into the repository. This checks the prompt's source handling, not classroom use.

Next: have the teacher review a real candidate visual and actual section readiness
in approved private storage before using either in class. A teacher must verify
classroom readiness and any use of the image separately.

Local verification: `python3 scripts/validate.py` passed; all 20 unit tests
passed; `git diff --cached --check` passed and the full staged diff was reviewed.
These checks do not evaluate the quality of an AI lesson draft or prove live
classroom use.

## Validator contract repair — 2026-10-21

A synthetic review found that a profile could point to the other prompt or
example, or duplicate the other profile's ID, while validation still passed.
The validator now ties each profile ID to its filename and the two supported
prompt/example pairs. It also checks private directory and filename patterns
without case sensitivity, so a capitalized `Private/` or `.ENV` path is flagged.

The same review found that staged content could differ from a safe working-tree
copy, a staged deletion or empty index could be hidden by untracked copies,
and a staged link could depend on an untracked target. A second pass now checks
staged Git blobs, file modes, required paths, contracts and links alongside
working-tree candidates.
The simple Markdown link check also handles optional titles.

Local verification: `python3 scripts/validate.py` passed; all 31 unit tests
passed, including eleven new tests for these cases. The Git regression fixtures use
only invented files in temporary directories. This is local source validation,
not a hosted check or privacy certification. The link check does not cover all
Markdown syntax or verify anchors and remote pages; review staged content and
publication text before any push.

Next: review the full staged diff, then publish this bounded repair through a
reviewed pull request and verify the hosted workflow.

## Ruflo development connection and public tutorial review — 2026-11-26

Added a project-level Codex MCP connection pinned to `ruflo@3.80.8`, using stdio
and the existing host approval and sandbox settings. This is optional repository
development tooling. It does not enable either classroom profile, connect school
accounts, schedule work or start model workers. The existing prompt paths,
synthetic examples and classroom configuration were preserved.

The first npm install failed during ONNX Runtime's Linux GPU-library download.
Inspection of Microsoft's published 1.30.0 installer showed that
`ONNXRUNTIME_NODE_INSTALL=skip` skips unbundled CUDA/TensorRT binaries while
retaining bundled CPU files. The retry succeeded. The connection sets that
option and keeps npm's cache in ignored project runtime storage. GPU and neural
execution were not tested. See [setup and removal](ruflo.md).

Verification on Linux with Node 24.22.3: the configured command completed MCP
initialization, discovered 394 tool definitions, and executed `system_info` with
the expected 3.80.8 version, project working directory, positive process ID and
supported Node version. Closing stdin stopped the server with exit status zero.
This proves a local tool call; advertised feature flags do not prove model,
memory, swarm or classroom execution.

The validator now parses only the reviewed `.codex/config.toml` shape, requires
a numeric version pin and stdio, and rejects additional host settings. Both
`.swarm/` and `.claude-flow/` are ignored and rejected if force-added. Six new
tests cover the accepted config, malformed TOML, host-setting changes, moving
version/transport changes, unreviewed TOML and forced runtime-state staging.
All 37 unit tests and the public-file validator passed locally. Review also
identified and fixed copying local runtime directories into test fixtures.

[Public Instagram findings](instagram-notes.md) link the matching district post,
a Ruflo overview and a Hallmark audit example. Retrieved captions were compared
with official documentation; cost savings and rendering prices remain unverified
promotional claims. Hallmark is a downloaded reference, not installed in this
starter, and no campus view was built.

Next: review this change through a pull request and check its hosted validation.
After merging, reopen Codex in the trusted project to load the connection and
try one synthetic lesson-readiness review. No paid model run or classroom trial
was performed. Hosted results must be verified separately from this local receipt.

## Selective development recall and toolbox review — 2026-11-26

Added a short current-state index and a dependency-free Python recall command.
The command reads only 11 named public Markdown sources on each invocation,
skips file/ancestor symlinks and oversized inputs, and returns up to three
file/line-cited excerpts within a default 4,000-character ceiling. It does not
index private workspaces, package caches, transcripts or runtime memory. The
current index is under 2,500 characters; the validator now enforces that ceiling.
Session instructions start with the short index and privacy boundary, retrieve
relevant passages, then update current facts and the existing dated record at
verified task boundaries. No background capture or new schedule was created.

The [dated toolbox review](toolbox-review.md) compares official repositories,
current release/maintenance evidence, licenses and operating costs. It identifies
QMD, MarkItDown and RTK OSS as conditional pilots, and records Ruflo 3.80.9 for
separate upgrade review. No candidate package was installed or runtime pin
changed. The existing Ruflo client configuration now selects 12 reviewed
memory/task/status tools, with regression checks for an empty, duplicate or
unreviewed tool list. This is client exposure filtering, not a sandbox or proof
of any particular host's context-token count.

Verification: all 54 Python tests passed, including 15 recall behavior checks.
The full public validator and staged whitespace check passed before publication.
The configured Ruflo 3.80.8 server again initialized, advertised 394 definitions,
contained all 12 selected names, executed `system_info` with expected project
context and shut down cleanly. No memory write, worker or model request was run.

The first retrieval trial incorrectly ranked fenced CLI examples above evidence;
regression tests now exclude fenced examples and preserve accurate source lines.
Specific probes `Ruflo installation`, `private records` and `QMD retrieval`
returned their expected source among the first three excerpts, using 1,043,
961 and 1,821 characters respectively with a 2,000-character limit. These are
character counts, not measured model-token or billing savings.
Broad `next useful tool` still retrieved generic/self-referential passages, and
`public private boundaries` ranked the privacy source third. This lexical system
needs concrete source terms; it is not semantic question answering. Revisit QMD
only if such misses justify model downloads and a maintained index.

An independent implementation review found no blocking correctness/privacy issue
and identified the broad-query limitation above. No private source link or
operational record was added to this public change. The current development
branch is based on open PR 4. Next: review the dependent pull request and its
hosted checks, then evaluate recall on the next actual development question.

## Full local toolbox and agent adoption — 2026-11-26 America/Detroit

The expanded adoption request explicitly included all reviewed memory frameworks.
PRs 4 and 5 were checked at their expected heads, with passing hosted validation,
then merged into main. The adoption change builds on that merged foundation.
The tested project runtime pin is now Ruflo 3.80.9; its actual MCP initialization,
394-name discovery, 12 selected-name check, `system_info` and clean shutdown
passed. Classroom profile templates remain disabled; explicit assistant roles
are documented separately from an unattended runtime.

All 13 local toolbox entries and their receipts are present. QMD, MarkItDown,
RTK OSS, Context7, Playwright, Caveman, both MCP memory servers, Mem0 and Graphiti
were installed in isolated local environments. Hallmark is installed as a local
Codex skill, and the Agency Agents source library is available on demand.
The [adoption record](adoption.md) gives versions, verified scopes, limitations
and the next useful workflows. Models, dependencies and synthetic stores remain
outside published source. No private records, paid model API or background
capture/sync was introduced.

Concrete results include source-preserving document conversion; local lexical
and semantic retrieval; real persistent memory/graph lifecycle checks; synthetic
browser interaction and Hallmark static/render audits; and explicit compression
with failure/recovery checks. These do not establish every optional LLM feature,
hosted service, reference MCP runtime or production outcome. Full QMD expansion
exceeded two minutes, while vector-only pilot queries took about 2.5–3.3 seconds.
The public QMD snapshot is restricted to the 13 approved Markdown paths and
requires an explicit source/index refresh after changes.

The launcher is inert for status/list, passes literal argument lists without a
shell, requires deliberate stdio startup, and never implicitly downloads a
package. It derives the Ruflo version from the project configuration. A reviewer
found a Context7 startup-marker mismatch; the guard was tightened and two
regressions passed. Fifteen launcher tests cover dispatch and no-launch cases.
Hallmark's installed payload is ignored and rejected if staged, and fixture
copying excludes that dependency. All 70 project tests passed; the public-file
validator and staged whitespace/diff checks passed before publication.

Several native workflows initially failed or hung under restricted execution;
the same bounded tests passed through the host's authorized native-process path.
The receipt distinguishes that permission issue from an upstream defect.
Doobidoo's hardcoded home-cache path required a local adapter; RTK's generic test
filter dropped assertion detail, so raw failure recovery/native quiet mode is
preferred. No global sandbox, browser policy, proxy or hook was disabled/enabled
to hide these results.

A preparation-role assistant produced the saved synthetic lesson draft. A second
assistant checked its 40-minute sum, source steps, choices, cleanup and preserved
unknowns against the original invented input. A teacher-drawn step card emerged
as a reusable demonstration/access/checkpoint aid. This is a digital example,
not classroom use or teacher approval.

Next: apply the conversion, source-hash/citation, retrieval, preparation and
independent-review path to one authorized task, then save its actual result in
the existing knowledge record. Compare memory engines on the same synthetic
questions before choosing a primary derived store; do not synchronize competing
copies automatically. Hosted publication evidence is separate from these local
checks. No production token or billing reduction is claimed.

## First real source workflow — 2026-11-26 America/Detroit

Applied the adopted tools to the official National Gallery of Art
[Claude Monet chapter](https://www.nga.gov/sites/default/files/migrate_images/content/dam/ngaweb/education/learning-resources/an-eye-for-art/aneyeforart-claudemonet.pdf)
from *An Eye for Art*. The unchanged source is 14,906,321 bytes, SHA-256
`dc16ae826402c1a7d7328a27a541f736f0f6194e1f49a93f981955d658134ecc`.
The original landing page's older size label was not used as file evidence.
Four physical pages map to an unnumbered cover and printed pages 12, 13 and 14.

MarkItDown 0.1.9 produced a retained conversion. Whole-page extraction mixed
columns, so a separate region companion was checked against all four rendered
original pages. Physical page 3 / printed 13 supports the water/bridge reflection
claims; physical page 4 / printed 14 supports the comparison and repeated-scene
activity. The source, full conversion and artwork remain outside this public
repository; source access was not treated as a whole-PDF CC0 license.

A separate local QMD index contains only that verified source companion, excluding
the draft, private workspace and default public-project corpus. Local source
queries located the checked passages; bounded original-section opening supplied
the exact activity when a semantic match instead returned background text.
This distinction preserves source evidence rather than treating retrieval scores
as answers. The existing public-project index was not changed by this source run.

An original five-minute looking routine and two-minute alternative were drafted.
An independent assistant opened the original PDF/renders and passed the factual
claims, physical/printed citations, timing sums and stated scope. The reviewed
draft hash is `29a990537a641f477895e0bf1c1633f7111715196176f95ad69b58e09eba04cb`.
Actual classroom fit, progress, display readability, standards and use remain
unverified. Resource links and operational handoff are saved in the existing
private case; no private case identifiers or classroom records are copied here.

The source protocol is now explicit in AGENTS and the working guide. For the
next source task, reuse current verified evidence; preserve/convert/retrieve only
what is needed, obtain a separate review, then update memory once. This change
adds no package, background schedule, source republication or school-record write.
Existing validation and tests were run before publication; there is no new code
behavior requiring an additional test suite. No production token-saving figure
or classroom outcome is claimed.

## On-demand briefing and Hermes adoption — 2026-11-26 America/Detroit

Implemented `scripts/briefing.py` for one explicit, cited JSON snapshot. It renders
Now / Next / Blocked / Sources with observed/proposed/unverified labels and
inspection dates. The 2,000-character default includes formatting and citations;
an over-budget result fails without partial stdout, dropped blockers or clipped
source references. Input is bounded to 64 KiB during reading. Duplicate keys,
invalid references, unsafe locations and future/offset-less dates fail; inspection
age over seven days is flagged without claiming current operational progress.

The formatter has no account lookup, source fetching, model call or state write.
`docs/briefing.md` documents source assembly and a separate revision/hash receipt.
The wholly invented `examples/briefing.synthetic.json` has a narrowly registered
synthetic-only validator contract; unknown JSON contracts remain rejected. The
explicit recall allowlist adds only the new guide, bringing it to 14 named public
Markdown paths. Existing classroom profiles remain disabled. The coordinator and
content-drafter paths use approved sources and private drafts, with no publishing
or scheduling action.

The first real private briefing used the existing reviewed Monet handoff and
preserved NGA chapter. Its complete output is 942 characters, with clickable
source citations and an explicit proposed display/time check. The source PDF,
draft and review still match their recorded hashes. Independent comparison passed
the facts and status labels; classroom use, readability, fit and current stopping
points remain unverified. The actual snapshot, source block hashes, output and
saved briefing view stay outside this public repository.

Installed the MIT Hermes Agent release v0.23.4 at commit `8fc037444731` in its
separate local toolbox. Its PM-managed Python 3.14.9 environment, 66 Python
distributions, required toolchain and exact lock/artifact hashes are recorded in
the local adoption receipt. The core installation excludes browser/computer-use
extras and occupies about 1.8 GiB. Genuine version/help, a restricted inspection
wrapper, MemoryStore add/reload/patch/remove and SQLite FTS5/session-search
lifecycle passed on a small approved public fixture; deletion was verified.
No local model endpoint was found, so model-backed assistant execution remains
unconfigured. The toolbox entry permits only `--status`, `--version` and `--help`;
profiles and this argument guard are not filesystem sandboxes.

All 102 existing/new unit tests passed, including 25 briefing tests, 44 validator
tests and 18 toolbox tests. Independent review found a clickable-link authority
delimiter defect; a regression now rejects malformed authority/IDNA forms while
retaining valid IPv6/ports. Public-data validation and complete staged review are
required before publication. The next useful step is an on-demand briefing from
the named records; real Hermes inference needs a configured provider and a
separate verified task. No measured token/billing savings or unattended operation
is claimed.

## Selective Anthropic references — 2026-11-27 America/Detroit

Reviewed the public @rickcodelab reel through caption and provider transcript,
then verified all seven named repositories against the Anthropic GitHub
organization. Canonical URLs and exact pins are in the adoption record. The
caption supplied no repository URLs, transcript type was unspecified and provider
timings slightly exceeded duration, so video timing is approximate evidence.

Downloaded all seven source checkouts into one local `anthropic-references`
collection, outside this public repository. Seven detached Git pins and 113
selected-file/license hashes passed verification (13 selected files). The
collection occupies about 87 MiB and has source, license and recovery receipts.
It is the fifteenth registered toolbox entry; status finds it and an attempted
run returns 126 without executing upstream code. No plugin, notebook, hook,
transcript miner, managed agent, model call, account or schedule was activated.

Added selective paths to the existing researcher, document-preparation and
review roles. The memory handoff now explicitly uses one canonical writer with
revision-aware reconciliation, avoiding the Quickstarts wiki's documented
concurrent-write loss. A matched existing-prompt/selected-skill trial is the next
evaluation method; its effectiveness and token costs have not been measured.
Playground's unsupported status, Launch Your Agent's unmaintained status, plugin
license/runtime boundaries and the tutorial's absent root license are retained.
No unlicensed tutorial content was copied into this repository.

Validation passed and all 102 unit tests passed. The existing reference-execution
test now checks both reference collections. An initial context-budget failure was
corrected by shortening the brain index to 2,460 characters; validation and the
full suite then passed. The 14-document recall allowlist remains unchanged;
upstream repositories and raw source evidence are not bulk-indexed. Independent
review, public-source snapshot refresh and live PR checks are recorded in the
publication receipt after this source boundary. Next: select one relevant skill,
run the matched invented-task trial and retain facts, citations and unknowns.

## Optional ideation reference — 2026-11-27 America/Detroit

Reviewed the public @practicalyai reel DgQ6NLcRYFn through its caption and spoken
provider transcript. It names an "anti algorithm" skill but supplies no author,
repository or setup steps. Transcript type was unspecified and timings exceed
reported duration slightly; the raw source and provider metadata stay local.

Independently verified the MIT project `mankidev/antialgorithm` at
`dd4c56ae82b16c7524fbdcb825400a3a8308f21f`, preserving its license and clean
detached source beside Hallmark. Its attribution to the reel remains unconfirmed.
Ten source/license hashes passed checks. No upstream script, plugin, history,
renderer, dependency or provider was run or installed. Its history/SVG side
effects are documented, not runtime-tested. Launcher entries remain at 15.

The existing design/review role gains an optional context-specific ideation
reference with standing voice, factual, accessibility, format and geometry
constraints preserved. It does not change current teaching, activate another
agent or establish a creativity/token-saving result. The matched effectiveness
trial remains a future task. Source trees and transcripts remain outside the
unchanged 14-document recall allowlist; the short index is 2,468 characters.

All 102 unit tests and public-data validation passed. Independent review and
publication/snapshot receipts accompany this source boundary. Next: consult the
reference for a named creative brief, then independently compare the result
with its actual constraints before promoting a runtime or changing a live asset.

## Scoped caption-tool adoption — 2026-11-27 America/Detroit

The @abdulawal.personal reel DgSGdy8MLFk supplied five names in its caption,
without repository URLs. The transcript returned 404/not_found; caption claims
are not treated as verified speech or independent performance evidence. Primary
source identities, pins, licenses and attribution limits are in the adoption
record. Its advertising count and blanket savings/free-access claims were not
adopted as project facts.

Installed Agent Reach core 1.6.1 from its correct security-fixed GitHub commit
`8d9ecc1f5521fe7d223cde782aaa4005695e2671`, with an isolated environment,
dependency lock, 50 installed core-source comparisons and preserved source.
The inspection adapter permits only status, genuine help and genuine version;
13 unsupported/mutation cases are rejected. Import-time config lookup is routed
to an absent tool-private path with HOME unchanged. Five local verification
groups and the parent-launcher integration passed. Platform setup, doctor,
channels, cookies, login and authenticated research remain unperformed.

Preserved complete EGM/Ponytail source trees as one status-only review collection,
including EGM's 17 tracked agent/resource files. A credited CC BY 4.0 Unslop
companion sits beside Hallmark; original source is unmodified. Claude Code Setup
was already present in the Anthropic reference collection. Added selective
minimal-change, actual-codebase setup and UI review guidance to existing roles;
no full marketplace/plugin, hook, metrics ledger, webhook or new provider ran.
There are now 17 registered entries; status remains a file-presence check.

Adopted EGM's fresh-context method through host delegation and a bounded source/
artifact packet. An initial reviewer saw peer-status material and disclosed that
limit; a replacement reviewer received no parent conversation or peer verdicts.
The fresh review passed with no open blocker, after correcting a stale inventory
sentence and the import-time config metadata lookup. Reviewers inspected source
and execution receipts without rerunning upstream code. This was a method pilot,
not full EGM plugin execution, an access-control sandbox or a savings benchmark.

All 102 unit tests and public-data validation passed. Launcher tests now cover
both manual inspection entries and all three reference collections. Classroom
profiles, validator and the 14-document recall allowlist are unchanged; the
short index is 2,464 characters. No private school input was imported. Snapshot,
review-scope and publication receipts retain actual checks and UTC provenance.
Next: use a named approved task to evaluate a broader capability; retain current
source/voice/accessibility/geometry constraints and measure costs before expansion.

## Resource review evidence contract — 2026-11-28 America/Detroit

**Scope and owner:** The repository implementation task extends the two existing
planning prompts, working guide and PR review checklist. Base source is commit
`970df860f9cdc57509b6113fb90890868ff3e58d`. This public change contains generic
methods and invented inputs only; actual resource inventories, source identifiers,
review findings and private case updates stay outside this checkout.

**Implemented locally:** Six review domains now cover accessibility,
privacy/security, tracking, content rights, functionality and instructional
agreement. Each check identifies its criterion, method, exact revision, result,
evidence, reason, owner and next action. The source/output scope and exclusions
are explicit. The existing prompts preserve verified lesson pacing, actual
materials, student choice, numbered visual/text steps, cleanup and re-entry.

The dependency-free `scripts/resource_review.py` validates an explicit record
and reports remaining release-review blockers. It rejects empty evidence for
observed results/applicability decisions; failed or unverified checks, mismatched
artifact/revision, automation-only accessibility and missing independent review
cannot produce a ready result. Synthetic evidence cannot clear a real release.
The command reads only the named JSON, never fetches evidence or executes its
text, and does not echo input values in its results/errors. Existing validation
and CI now check the synthetic contract without private inputs or new services.

**Evidence:** Baseline validation and 102 tests passed. After implementation,
all 124 unit tests passed (19 review-contract tests and three validator integration
cases added). The new cases exercise missing evidence/domains, stale versions,
different artifacts, failed/unknown checks, self-review, synthetic release blocking,
malformed/oversized input and inert evidence text. The invented example remains
valid with its unresolved checks; it does not pretend an artifact was inspected.
The W3C, DOJ and Copyright Office sources listed in the working guide were opened
on the stated date. No exact district deadline or legal approval was inferred.

**Limits and next action:** This is record validation, not a website scanner,
full WCAG evaluation, identity verification, legal determination, deployment
gate or live classroom trial. Schema validation cannot prove evidence truth or
scope completeness. Both classroom profiles remain disabled; no model call,
paid worker, new schedule or private integration was started. The coordinator
independently reviewed all changed source, documentation, examples and tests;
no material findings remained. A separate coordinator rerun passed validation and
all 124 tests; staged whitespace checks passed. This review covers the generic
implementation and invented evidence contract, not any real teaching artifact.
Publication proceeds through the existing reviewed PR process; the PR and Git
receipts establish the actual release, rather than this pre-publication note.

## November 28, 2026 — SkillSpector intake and selective ECC verification

**Goal and owner:** the coordinator adopts a small, tested security intake step
for new or updated third-party skills. The scanner runtime and the public
development method are separate from classroom profiles and school systems.
The two supplied Instagram captions were retrieved; their audio and exact
on-screen setup prompts remain unverified. Source/revision details are in the
[adoption record](adoption.md#skillspector-intake--november-28-2026).

Installed genuine NVIDIA SkillSpector v2.13.7 from commit
`c323ad4c43e3c8f2de051572cc25b2711d11e648` in an isolated Python 3.13.5 environment,
using the upstream frozen lock. All 169 installed scanner-package files matched
the pinned source. Runtime version, source/lock hashes, installed distributions,
and reproduction steps are retained in the local provisioning receipt.

Implemented `scripts/skill_gate.py` and registered its restricted route in the
existing toolbox launcher. It retains one private candidate snapshot, binds
files and reports by hash, verifies the local scanner, and uses fixed static-only
arguments. It requires consistent coverage, analyzer and reference evidence,
zero active/suppressed findings and an exact complete SAFE result. Missing
scanners, mismatched pins, malformed reports, timeouts and partial/caveated
results stop intake. The command does not install the candidate; promotion must
use or recheck the same retained bytes. Project instructions now require this
route before third-party skill additions or updates.

**Actual trials:** an invented ordinary skill passed; an invented instruction
override was blocked with an upstream HIGH/DO_NOT_INSTALL result. An invented
missing-helper skill and the original ECC verification-loop skill both returned
raw SAFE/exit-zero reports with `complete_with_caveats`; the gate blocked both.
A separate 1.2 MB invented input confirmed upstream partial analysis and CAUTION.
All genuine scans recorded LLM analysis disabled and no inference usage.

**Independent review and correction:** a fresh-context reviewer found that the
first gate version trusted summary coverage without reconciling every detailed
counter. Contradictory reports could pass despite failed analyzer or reference
evidence. Added typed, consistent coverage counters, the pinned analyzer roster,
work-accounting checks and reference-resolution checks. All four reproduced
contradictions now block; the genuine complete report still passes. The fresh
reviewer reran 41 gate/launcher tests, verified the 169 file mappings and found
no remaining blocking defect in the stated scope. The coordinator reran the
real benign gate after this correction and observed a pass.

**Validation:** public-data validation and all 125 repository tests initially
passed. After preserving the resource-review update from main at
`0202bf5f35d81af3f36630977c67fe4cd0de7b63`, validation and all 147 combined tests passed.
The new cases include 20 gate tests and three launcher tests. Coverage includes
wrong pins, changed snapshots, symlinks/special files, literal arguments,
clean child environment, output/time bounds, secret-safe errors, bad JSON,
zero-exit CAUTION, caveated coverage and contradictory report details. The
reviewed source hashes and execution receipts are retained; live PR/CI records
are authoritative for hosted publication status. Existing CI remains
dependency-free and does not run upstream scanner or model services.

ECC at `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` contributes a selective method:
define success, run relevant checks, inspect the actual diff, and distinguish
local tests from target acceptance. Manual review found that its original
security example could print suspected secrets. That example, generic tool
assumptions and blanket coverage targets were not adopted. Its unchanged skill
is retained as evidence, not installed; the full ECC plugin remains unreviewed.

**Limits and next action:** the coordinator applies intake to the next requested
skill addition/update, then performs the existing usefulness trial and a separate
review of any plugin hooks, commands or tool servers. Static scanning is not a
runtime sandbox or a universal installation interceptor. OSV dependency lookups
may use the network. Local integrity receipts are not publisher signatures or
proof of all transitive dependency contents. On a new workspace, verify or
restore the pinned scanner before intake; absence blocks rather than downloads.
No new recurring task, paid model endpoint or classroom integration is needed.

## November 28, 2026 — Task routes and master-prompt alignment

**Goal and owner:** the coordinator connects the adopted intake and verification
methods to the instructions a task actually loads. The scope is the existing
public starter and separately maintained private operating sources; no new
service, department, runtime or competing master is introduced.

Added one task selector for ordinary preparation, changed shared resources,
consequential code/prompt changes and third-party skill intake. Entry instructions
point to it. The lesson prompt now explicitly conditions the full resource audit
on producing or revising a shared resource; its timing, shortage and access checks
remain. The room-reset prompt already had the appropriate condition and is
unchanged. Consequential prompt changes now use actual output checks, the existing
fresh-review handoff and separate local/target/classroom evidence. Source pointers
must be updated deliberately; a saved instruction does not update account settings,
old chats or schedules automatically. First-party prompt editing is not third-party
skill intake.

Preserved the historical synthetic lesson draft and identified its retained source
revision rather than treating it as a trial of today's prompt. The undated initial
milestone now points readers to dated results. The compact index remains within
2,500 characters. All code, disabled profiles and private-data boundaries remain.

**Actual checks:** public validation and all 147 existing tests passed. A bounded
recall query returned the new task-route sources and its normal clipping notice.
A separate worker produced 12 actual text drafts across six invented cases, using
baseline and revised instructions. The coordinator inspected short-answer and
message brevity, distinct section checkpoints, normal/short/access lesson variants,
35/20-minute flows, a 45-minute work plan, a 10-minute cleanup proposal, stale
revision evidence and SAFE-but-caveated skill handling. Teaching choices, unknowns,
cleanup and re-entry were retained; ordinary planning did not require a scanner.
The paired trial used one worker with both versions and expectations visible;
incidental historical-note exposure is disclosed. It is not a blind benchmark,
measured improvement or classroom trial. Detailed private companion revisions,
trial outputs and preservation receipts stay in the existing private record.

**Review and next action:** independent review receipts identify exact source
hashes, inspected scope and context limits. Final hosted checks and publication
are established by the live PR receipt. The coordinator applies the matching
route to the next authorized task and records actual output evidence. Physical
printing, device acceptance and classroom results still require their own checks.

## November 28, 2026 — Five practical teaching requests

**Goal and owner:** the coordinator adapts five teacher-request categories from
the linked AI4Teachers carousel into the existing two prompts and content-drafter
role. The six source slides and caption were inspected. This is original
first-party prompt maintenance; no upstream skill package or source artwork was
installed or republished.

The lesson prompt now selects a full lesson, one activity with a same-goal
fallback, or a visual skill builder with material-accurate intermediate steps,
practice, student choice and an observable check. Separate section checkpoints
remain separate. The routine prompt supplies teacher words, student actions, a
visible check and a respectful restart; recording can wait until feasible. Family
updates default to one concise factual draft with completed and planned work
distinguished. Small questions keep proportionate answers.

**Actual checks:** a separate worker produced eight text responses to wholly
invented lesson, activity, handout, routine, family, calculation, planning and
review-charter requests, without the acceptance checklist or peer verdicts. The
coordinator checked source agreement, 40/20-minute lesson timing, an 8/4-minute
activity with shared supplies, intermediate pencil-overlap specifications, a
10-minute preparation budget, factual family wording, a one-line calculation and
a 15-minute weekly capacity limit. The handout request remained a text/layout
specification; the review charter remained a design. The detailed inputs, raw
outputs, exact source hashes and independent-review findings stay in the existing
private record.

Public-data validation and all 147 existing repository tests passed. The final
source manifest and reviewed staged diff bind these local checks to this
five-file revision. Hosted PR checks and publication status must be confirmed
from the live PR receipt. Existing code, profiles, toolbox entries and services remain
unchanged. These are output and preservation checks, not a controlled comparison,
measured time savings, a rendered handout trial or classroom evidence.

**Next action:** use the relevant route for the next authorized teaching request,
with current section evidence and available materials. Actual printed resources,
physical fit and classroom outcomes require their own evidence. No recurring
task, external message or school-system change was created.


## Recovery and bounded recall check — 2026-11-29 UTC

The user authorized closing the verified operating gaps with existing tools.
No additional framework, model provider, memory writer or schedule was added.

A clean-directory drill restored public commit `24e97e0` from a 348,160-byte
Git source archive (SHA-256 `041d08245f74bf35981773d6273b33eb29d470d4306e540346af660ab7acac54`).
All 38 regular files matched Git blobs and SHA-256. Dependency-free recall ran
under Python 3.12.14 with isolated/no-site-package options; three bounded source
probes, fresh-process repeats, all 147 tests and the extracted-copy validator
passed. No Git metadata, environment, packages, models or private state were
copied. The durable recovery bundle includes actual source bytes and receipts.
This proves the minimum public fallback, not a clean OS or full toolbox restore.

An actual presence check found the required SkillSpector runtime missing from
this resumed workspace. Restoring the already-reviewed v2.13.7 source pin and
frozen lock under Python 3.13.5 reproduced all 169 scanner files and 73 locked
distribution versions. Genuine static benign and instruction-override fixtures
respectively passed and were blocked; actual missing-runtime and wrong-pin
checks failed closed. No LLM setup or candidate execution was enabled. Dated
installation records remain distinct from current presence and runtime health.

Three fixed public setup questions compared the same 14-file snapshot in separate
fresh answer contexts. Complete packets contained 153,975 characters (full source),
5,877 (first-pass excerpts) and 17,970 (current index, excerpts and opened original
sections). Initial excerpts missed decisive current evidence and surfaced a
historical pin. Independent original-source review found current recovery/QMD
answers in the routed condition, with a derived-memory wording omission and minor
citation precision limits preserved in the actual answers. The routed packet was
88.3% smaller in characters than the deliberately broad experimental condition.
That is not a token, billing, autonomous tool-call or preparation-time saving.
Local retrieval timings include subprocess startup and exclude model response.
Actual tokens/billing, classroom outcomes and memory-engine comparisons were
not measured; the routed follow-up was selected after seeing initial omissions.

The observed named-topic failure led to three failing synthetic regression tests.
Recall now ignores English question words and prioritizes matching source filenames
and titles ahead of generic term coverage. It still reads the exact 14-file
allowlist and preserves budgets, line citations, fence exclusions and symlink
boundaries. A rerun selected the Ruflo source more directly; other natural queries
still need the current source map and original-source reads. No new model-answer
trial is claimed for that code change. The working guide records this limit and
the tested recovery route. All 150 local tests and starter validation passed
before this documentation update; final staged verification is required before
publication.

Next: retain the reviewed release archive and receipts, refresh derived retrieval
after final source edits, and use the complete source-routing method on the next
authorized task. Record only actually exposed usage metrics; do not invent model
token savings or teacher observations.

## Scoped correction learning — 2026-11-30 America/Detroit

**Goal and owner:** the coordinator integrates correction learning into the
existing working guide, operating route and two prompts. Explicit corrections
apply within scope; inferred preferences remain candidates; temporary conditions
need rechecking. Accepted useful features are preserved in their own scope.
Observed failures remain separate from causal hypotheses, and critical
requirements map to output evidence. Existing private records remain the place
for real examples and operational source links.

The procedure separates saved, loaded, executed and classroom-tested evidence,
consolidates superseded rules with rollback, and requires a comparable baseline
before improvement claims. Urgent tasks receive the smallest usable authorized
result. No new standing agent profile, tracker, dependency, schedule or integration
is added to this starter; existing privacy boundaries, disabled profiles and
historical examples remain.

**Actual local checks:** at candidate `caf856a`, starter validation,
all 150 existing tests and the complete diff check passed. A fresh-context
independent reviewer separately reran the validator and all 150 tests, inspected
the complete six-file source diff and found no material source defect. Validation
caught an initial over-budget index, shortened to 2,476 characters. Bounded recall
returned the new section with source-line citations. No wording-mirror tests or
replacement historical fixtures were added.

**Actual output trial:** one separate worker produced 13 responses to wholly
invented cases, with shared worker context disclosed. The cases cover immediate
instructions, temporary conditions, conflicting section plans, missing visual
transitions, format preservation, evidence/metric claims, existing review limits,
exact specifications, family wording, a capacity-bound plan and a reviewer handoff.
Two cases used the exact revised lesson-readiness and room-reset prompts with
their existing fictional fixtures and supplied constraints.

The lesson case supplied a 35-minute ordinary class, 20-minute fallback and
same-goal access without paragraph reading or color discrimination. Its stock
allocation remained within the invented supply counts. The room case fit a
10-minute preparation limit and retained the temporary-condition recheck and
no-transition-logging constraint. A fresh reviewer inspected actual outputs and
source/input/output hashes. The final text requirements passed; visual matching,
rendered pagination, physical access and classroom outcomes remain unverified.

One lesson response initially used a host-calendar date without an explicit task
timezone. After the coordinator supplied the user-facing clock omitted from the
handoff, the worker preserved the original and made a date-only correction. A
manifest description was also corrected to name each case's corresponding input
file; input hashes were unchanged. These repairs remain in the evidence. This
is not a claim of perfect first-pass performance or a measured improvement.

Exact public prompt SHA-256 values:
- Lesson readiness: `a80d464da2ad556d69ce4df5027b9c2de7dceab42bd519c724eb453131b9345f`.
- Room reset: `3c94dcc274f5ee83557f9e5c2095666de04a8dab51f668914769f9134f4b811f`.

The coordinating task retains raw trial/review evidence in its approved private
record; no private source material or identifiers are copied here. The trials
were direct assistant outputs, not a Ruflo runtime run or isolated/blinded model
comparison. No comparable outcome baseline, teacher-time measurement or classroom
test exists. Structural tests and saved prompts establish no account-wide
integration or operating classroom service.

**Next action:** use the saved procedure on the next authorized relevant task
and retain observed outcomes in the existing record. Verify publication and hosted
checks through their own receipts. Stop adding rules once the bounded acceptance
checks pass; keep actual classroom and physical evidence separate.

## Visual accuracy regression — 2026-12-13 America/Detroit

**Scope:** a small reviewer-anchored ruler/photo consistency check and
PDF-scope preservation test. No new agent, service, subscription or runtime was
activated. Existing teaching prompts, disabled profiles and privacy rules remain.

**Actual public synthetic sample:** invented ruler anchors yield FAIL when an
illustrated 3-inch span contradicts a 4-inch written specification, and PASS when
the corrected span matches 4 inches using the same 0.2-inch tolerance. All ten
candidate unit tests passed locally under Python 3.13, and the sample JSON
matched the recorded output. This is **synthetic test evidence**, not a measured
change in classroom accuracy or teacher time.

The optional private PDF-pair flow checks extracted text and exact rendered pixels
outside the allowed edit; a green-object detector works only inside a
reviewer-selected crop. A reviewer must verify ruler labels/anchors. Missing
verification yields UNVERIFIED, not an automatic visual approval. Real teaching
files, screenshots and anchor manifests remain outside the public checkout.

**Release evidence:** GitHub's existing validator and full starter suite must run
on the proposed pull request. Publication in a review branch is not a merged
release; check the complete diff and CI before approving a merge. Physical cut
measurements, print legibility and classroom outcomes remain unverified.

**Owner and next action:** coordinator to inspect hosted checks and the PR diff;
Chris to decide whether to merge after review. Run a real-ruler material sample
separately before classroom batch cutting.

## Offline Visual Proof adoption pilot — 2026-12-13 America/Detroit

**Owner and scope:** the existing QA coordinator extends the visual-accuracy
review path with one optional, local HTML comparison sheet. No new agent, memory
store, account integration or scheduled worker is created.

**Implementation:** `scripts/visual_proof.py` compares the existing verified ruler
anchors and adds before/after visuals, measured lengths, PDF-preservation status,
a printable one-inch CSS bar, and explicit human/physical review boundaries.
Synthetic reports require only Python stdlib; a private PDF comparison needs
locally supplied PyMuPDF. Reports contain embedded pictures and remain private.
A refused or incomplete page-text check, nonpassing overall audit, unverified
anchors or missing PDF-preservation result blocks review-ready status.

**Executed local checks:** eleven new synthetic Visual Proof regressions plus the
ten existing visual-accuracy checks passed (21/21 focused). Red/green test
reproductions caught two fail-open status cases and the incorrect default print
paper. The invented 3-inch/4-inch fixture produced FAIL/PASS measurements but
a BLOCKED release status because no PDF preservation was checked. A separate
local original/candidate PDF review (private files, not published here) reproduced
one mismatch, a corrected match and 14 unchanged pages. Its rendered HTML
proof sheet and US Letter export were visually inspected. It did not establish
physical ruler calibration, printer scaling or a classroom outcome.

**Candidate programs:** upstream Betterleaks, axe-core/Playwright and Skillland
were reviewed for bounded follow-on experiments; none was installed, connected,
executed on account data, granted network access, or represented as a working
runtime in this update. Third-party security/permission intake and a synthetic
red/green output are required before promotion. Existing SkillSpector remains
the intake gate; Skillland's structural grades would not replace it.

**Approval boundary:** this work is on the existing review PR only, not merged.
Read the exact diff and hosted full-suite result after the new revision. Preserve
the accepted two teaching prompts and existing disabled profiles. Do not add
private artifacts, student details or real reviewer anchors to this public repo.

## Visual QA regression review — 2026-12-15

The starter validator rejected both new example JSON paths at 3ce7c02 before
tests ran. The strict registration in d19d2da resolved that failure. The
review branch passed hosted run 49189708606 before this follow-up.

The validator now requires the proof script, tests and guide. Three regression
tests reproduced missing verdicts, invalid caption inputs and changed targets
or tolerances before repair. All 25 focused tests passed afterward. A temporary
two-page fictional PDF trial reached human review for a 3-to-4-inch correction
and blocked a missing phrase and an unrelated second-page edit separately.

The QA coordinator checks hosted validation on the new commit. Merge awaits
owner review. Physical print scale and classroom use remain unverified.

## Visual Proof correction guidance — 2026-12-15

The QA coordinator added in-place comparison, page-specific correction advice,
source overwrite protection and optional strict exit codes. Fixed page counts
being mixed with pixel counts. All 28 focused tests passed. A temporary fictional
two-page trial accepted a corrected strip for human review, counted exactly
100 changed pixels on page two and blocked an additional half-inch shortfall.
Browser preview was unavailable. Check mobile layout and interaction before
rollout. Owner approval is still required for merge.

## Automatic scoped security audit — 2026-12-30 UTC

**Goal and scope:** the assistant runs security checks during authorized source
and hosted-site work, rather than asking the owner to operate a separate tool.
The existing public validator/CI stays offline. Target configuration and actual
observations/reports remain outside this public checkout. No dependency, new
dashboard, background schedule or active classroom profile was added.

The standard-library formatter validates bounded version-1 private snapshots,
exact source revisions, per-observation UTC times and fixed-schema observations.
It preserves 20 unresolved catalog controls beside narrower automatic checks,
required-evidence blockers and explicit collection limits. Private paths reject
checkout containment, symlink components and overwrite; reports are created with
mode 0600. Errors and summaries exclude raw input values. Existing resource-review
checks and all six domains remain intact.

The read-only HTTP observer requires explicit HTTPS origins and routes, verified
TLS, exact-origin redirects, at most five requests and one mebibyte per response.
A cancellable Linux/POSIX worker enforces a ten-second request deadline across
connection setup, headers and body reads. Unsupported worker support fails
closed; injected transports are synthetic test seams. The observer retains only
sanitized statuses, count, reason code and time. It does not establish complete
application authentication, database policy, password storage or overall safety.

**Actual verification:** public validation, the staged-diff check and all 237
repository tests passed. Of these, 55 new focused tests cover snapshots,
provenance, scope/gating, private paths and permissions, output/error redaction,
request limits, redirects, credentials, timeouts and body bounds. Fixtures and
transports are wholly invented and make no live requests from CI.

A first source review reproduced slow-response timeout, omitted observation
provenance and intermediate worker-bootstrap error defects before repair.
That review disclosed incidental peer-status exposure after its original
findings. A separate clean-context final reviewer then inspected the resulting
source/docs, independently passed all 55 focused tests and additional synthetic
worker cancellation/reaping checks, and reported no material scoped findings.
Final review SHA-256 values for the two modules respectively:
`8688ba75fb97a5f445620f81c751f40fbf5d39ea1c43cc5b041df240a30a47bf` and
`31ba257d74dbe8d668bd627d1a6ddd7a49a9c56fa4bba917889261b4db5b6f4f`.
Actual private observations and publication receipts are not copied here.

**Next action:** verify this review branch's hosted CI and complete the existing
authorized release process. Subsequent assistant tasks load the automatic route,
recheck affected targets and preserve unresolved evidence. A source review or
successful report generation is not a comprehensive application approval or
proof of an enforced production deployment gate.

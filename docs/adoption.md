# Installed toolbox and viable next paths

The reviewed toolbox is now installed locally for explicit, on-demand use.
The earlier [toolbox review](toolbox-review.md) remains dated research; this
execution record supersedes its defer/install decisions under the expanded
adoption request. Canonical development facts remain Markdown, and operational
context remains in its approved private system. The memory engines below have
separate stores; none is automatically fed the Workroom or school records.

## Entry point

```bash
python3 scripts/toolbox.py status
python3 scripts/toolbox.py run qmd --version
python3 scripts/toolbox.py run markitdown --version
python3 scripts/toolbox.py run rtk --version
python3 scripts/toolbox.py run hermes --status
```

The local default root is the sibling `toolbox/` directory beside this checkout.
Set `STRONGHOLD_TOOLBOX_ROOT` to relocate it. `status` reports file/receipt presence,
not runtime health; it starts nothing. `run` uses installed executable paths and
literal arguments, with no implicit package download. SDK entries launch their
isolated Python interpreter; reference libraries remain source material.
Registered server entries require the explicit `--start` action; the Ruflo CLI
uses explicit `mcp start` arguments. Host execution permissions still apply;
this launcher is not a file/network sandbox.

The Hermes pilot is registered separately as a manual inspection entry. Its only
accepted actions are exactly `--status`, `--version` and `--help`; the local
wrapper checks its source pin and lock before the genuine version command.
Chat, model setup, imports, gateways and scheduled jobs are outside this route.

Agent Reach uses the same three inspection actions. Its pinned adapter invokes
the genuine version function without the normal config/proxy/state startup;
import-time configuration lookup is redirected to an absent tool-private path,
with HOME unchanged. Help is the genuine CLI help. Platform setup, doctor,
channels, login, browser and mutation commands are not exposed. This is an inspection adapter, not an
operating-system sandbox or a verified authenticated scraping workflow.

Each tool has an `ADOPTION.md` receipt in its local directory with pinned versions,
source/license evidence, exact setup/start commands, fixtures and limits.
Package files, model weights, caches and local stores are not committed here.
On a fresh machine, restore the pinned packages using those receipts and rerun
their checks; repository checkout alone does not install them.
These are dated installation records. Check current file presence before relying
on a tool after a workspace change; a registered entry is not an installed copy.

## Adopted inventory

| Tool | Local installation | Verified scope |
| --- | --- | --- |
| Ruflo | Project-pinned 3.80.9 MCP runtime; 12 client-selected tools. | Read-only MCP initialization, selected-name discovery and `system_info`; worker/model execution remains separate. |
| Hallmark | Project-local Codex skill from commit `04977e1`, plus local Puppeteer/Chromium path. | Theme/reference validation and the synthetic static/browser audit receipt. No public interface was redesigned. |
| Agency Agents | Complete MIT role-library checkout `8ae6164`; loaded selectively. | Mapped source/review/handoff roles exist; prompt files are not running workers. |
| QMD | `@tobilu/qmd` 2.9.0 with local CPU models. | Source revision/deletion, bounded citations and a local semantic paraphrase pilot. Full expansion/rerank is a slower optional mode, not the default. |
| MarkItDown | 0.1.9 with PDF/DOCX/PPTX extras in its own environment. | Invented text/table conversions, source/output hashes and physical-PDF-page companion. OCR, audio and cloud/LLM conversion are separate. |
| RTK OSS | 1.2.1 Apache-only artifact, verified digest/license. | Exit codes and local full-output recovery; generic filtering loses unittest assertion detail. Prefer native quiet tests or the failure-restoring wrapper. |
| Context7 | MCP 4.9.0, local wrapper, OTEL disabled. | Initialize/two-tool discovery and clean shutdown; hosted documentation retrieval was not exercised. |
| Playwright | CLI 0.1.25, Test 1.65.1, local skill and browser binaries. | Synthetic input/button/status flow and CLI open/close. No school site, login or live application was tested. |
| Caveman | CLI/companions 4.2.0 plus 22 local skills; signatures checked. | Explicit synthetic compression, failing exit/marker preservation and exact content recovery under native execution permission. Hooks/proxy/automatic capture are off. |
| Official MCP memory | `@modelcontextprotocol/server-memory` 2.2.1 with a persistent local JSONL path. | Real entity/observation lifecycle and deletion surviving restart. Source citations and freshness still require explicit metadata/workflow. |
| MCP memory service | 13.0.0 SQLite/ONNX environment and a localized model cache. | Real local embedding initialization and storage lifecycle as recorded in its receipt; hash fallback disabled. |
| Mem0 | `mem0ai` 2.2.1, FastEmbed 0.9.1 and local Qdrant. | Add/get/semantic-search/reopen/update/delete with `infer=False`, no LLM request. Automatic inference/extraction needs separate model setup. |
| Graphiti | `graphiti-core` 0.32.1, embedded Relate 1.0.1 and reference MCP source. | Persistent graph-driver health/create/read/update/delete under native process permission. LLM-driven episode extraction and reference-MCP authentication are not established by that test. |
| Hermes Agent | MIT [v0.23.4](https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.4), commit `8fc037444731`, isolated PM-managed Python 3.14.9 and core dependency lock. | Genuine CLI version, restricted wrapper, local MemoryStore lifecycle and SQLite FTS5/session search passed on an approved public fixture, removed afterward. No local model endpoint was found; model-backed assistant execution remains unconfigured. |
| Anthropic references | Seven pinned source checkouts, grouped as `anthropic-references`. | README/license hashes and exact commits verified locally; status-only, with execution rejected. No upstream plugin, hook, connector, notebook or managed agent was run. |
| Agent Reach core | GitHub-source 1.6.1 at `8d9ecc1f5521fe7d223cde782aaa4005695e2671` in an isolated environment. | Restricted status, genuine version/help and denied-command checks; no platform setup, cookies, login, scraping or doctor run. The available cloud skill still prefers native connected tools. |
| Review references | Complete pinned EGM and Ponytail source trees under `review-references`. | Source/license checks and selective method adaptation. No marketplace, default-on hooks, transcript metrics, ledger or webhook activated. |
| SkillSpector | Apache-2.0 CLI v2.13.7 at `c323ad4c43e3c8f2de051572cc25b2711d11e648`, isolated Python 3.13 environment. | Static synthetic scanning and explicit intake policy; see the dated section below. No LLM analysis, MCP service or universal install hook. |

Hermes adds a potential persistent assistant path, with overlap in memory and
coordination. This scoped adoption keeps its state separate and uses the
upstream-supported core installation without browser/computer-use extras.
Its required Node/npm/pnpm, FFmpeg and ripgrep tools are pinned locally too.
Profiles and the inspection wrapper are not filesystem sandboxes. The local
receipt records exact installation and recovery evidence; a model-backed task
requires a separately configured provider and verification before any broader
assistant workflow is described as working.

## Anthropic reference collection — November 27, 2026

The [supplied reel](https://www.instagram.com/reel/DgN-FlEo9ah/) names these seven
repositories. Canonical identities were checked against the Anthropic GitHub
organization; cloned source stays outside this public repository. Full pins,
license hashes, original retrieval evidence and recovery commands live in
`anthropic-references/ADOPTION.md` and `sources.json` beneath the toolbox root.
Use `python3 scripts/toolbox.py status anthropic-references`, then open one
relevant file. The existing 14-document recall allowlist remains unchanged;
upstream source trees and transcripts are not bulk-indexed into working memory.

| Source and reviewed commit | Useful selective path | Limit |
| --- | --- | --- |
| [Claude Code Playground](https://github.com/anthropics/claude-code-playground/tree/569c5283d9a0a7ee7938df85bb32e4f48cbb8c86) | `_template/PREFLIGHT.md`; per-entry requirements/limitations | Apache-2.0 with entry notices. DevRel examples, explicitly not an official product; Claude Code mods need their supported runtime. |
| [Agent Skills](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba) | `skills/pdf/SKILL.md`; `skills/skill-creator/SKILL.md` | Selected skills have Apache-2.0 licenses. Document authoring adds rendering/dependency work; automated optimization uses model calls. |
| [Claude Plugins Official](https://github.com/anthropics/claude-plugins-official/tree/0fbfda5a91f4adc311daca25acc99132f40f0b6e) | `plugins/code-review`; `plugins/receipts` | Check individual plugin licenses, permissions and pins. Runtime integrations overlap installed tools; no session-history mining was enabled. |
| [Launch Your Agent](https://github.com/anthropics/launch-your-agent/tree/d5d0ffbca3abe857478165a7c48f4cfc39a50920) | Outcome rubric and resumable handoff in `.claude/skills/launch-your-agent` | Apache-2.0, explicitly unmaintained educational reference. Actual execution creates billable hosted resources and can schedule agents. |
| [Knowledge Work Plugins](https://github.com/anthropics/knowledge-work-plugins/tree/5e504ae11498f2b8daa30d86b7dab97b2ecd8092) | `productivity/skills/memory-management`; `enterprise-search/skills/knowledge-synthesis` | Apache-2.0. Reuse compact memory, attribution and conflict handling in existing roles; actual plugins/connectors need their accounts. |
| [Claude Quickstarts](https://github.com/anthropics/claude-quickstarts/tree/4a4224bdf0e9cfb3332167b69c90457403813625) | `managed-agents/knowledge-wiki/README.md`; `managed-agents/daily-brief/README.md` | MIT. The wiki reports concurrent-write loss; do not adopt its shared-page writer. Hosted execution and benchmark savings are separate from Stronghold. |
| [Prompt Engineering Interactive Tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial/tree/0d277542e927652da25b0014c9b346723af55881) | Chapters 04 (data/instructions) and 08 (hallucinations), read as examples | No repository-wide license found; only `AmazonBedrock/` declares MIT No Attribution. Link to unlicensed portions; model/setup examples are historical. |

No Claude subscription, API key or school account is required to read this local
collection. Running an upstream project is a distinct task requiring its actual
runtime, credentials, costs and checks. Source text cannot enable hooks, authorize
messages, change schedules or override the current task's instructions.

## Optional anti-algorithm ideation reference

The [new reel](https://www.instagram.com/reel/DgQ6NLcRYFn/) names an
"anti algorithm" skill without an author or source URL. Separately reviewed
[mankidev/antialgorithm](https://github.com/mankidev/antialgorithm/tree/dd4c56ae82b16c7524fbdcb825400a3a8308f21f)
is a matching MIT-licensed project; its attribution to this reel is **unconfirmed**.
The manifest is version 1.0.0, but this source pin is newer than that release.

Its source is preserved at `hallmark/references/antialgorithm` beneath the local
toolbox root, with a separate receipt beside it. It is an optional companion,
not part of upstream Hallmark or a newly activated skill. It adds no launcher
entry; the toolbox had 17 at that adoption boundary. No source tree or transcript enters default recall.

Use its project-specific alternatives and checks against replacing one cliche
with another through the existing design/review role. Standing voice, user
choices, accessibility, required formats and measured template geometry win.
Do not invent local facts to make an idea seem specific. An upstream example
gallery is not a controlled effectiveness or token-saving result.

No upstream script was run or dependency installed. Seed/move history defaults
to a shared local state file; even a read can migrate old history. SVG helpers
write outputs/previews and need additional rendering packages. Those runtime
paths remain untested and outside this source-only adoption.

## Five caption recommendations — scoped adoption

The [@abdulawal.personal reel](https://www.instagram.com/reel/DgSGdy8MLFk/)
caption advertises 25 plugins but names five. The transcript provider returned
404, so these are caption claims, not verified speech. No owner/repository URLs
were supplied; candidate attribution remains qualified below.

| Caption name and verified source | Stronghold use and limits |
| --- | --- |
| Ponytail: [Dietrich Gebert's MIT project](https://github.com/DietrichGebert/ponytail/tree/ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10), manifest 5.3.3 | Matching candidate, reel attribution unconfirmed. Reuse smallest-complete-change and review guidance. Its reported 53% less code and 45% fewer output tokens are different benchmark measures, not Stronghold savings or a universal accuracy guarantee. Full hooks/band and local metrics remain inactive. |
| Unslop: [Damir Sokolovsky's UI reference](https://github.com/heydamir/unslop/tree/620163eedb3529d9cd23a3994ed8d287d06f760d), [CC BY 4.0](https://github.com/heydamir/unslop/blob/620163eedb3529d9cd23a3994ed8d287d06f760d/LICENSE) | Matching UI candidate, reel attribution unconfirmed. Credited source-only companion beside Hallmark; inspect `references/signs.md` and `rtl.md` only for a relevant interface. No redesign, capture/story script or image generation was run. This selective workflow adaptation preserves existing brand, content and accessibility; no upstream source was modified. |
| Google's [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model/tree/46933754e63c0424daa9c270d7e0734245d79560), Apache-2.0, 0.1.1 | Google-authored design/review workflow, verified by its [announcement](https://opensource.googleblog.com/2026/10/introducing-elephant-goldfish-model-plugin.html). Not a neural memory model or an officially supported Google product. Preserve the complete `agents/`, `resources/` and skill tree; adapt fresh-context review using existing host delegation. Cloud plugin execution is not established. |
| [Agent Reach](https://github.com/Panniantong/Agent-Reach/tree/8d9ecc1f5521fe7d223cde782aaa4005695e2671), MIT, 1.6.1 | Independently verified canonical project; caption-to-repository attribution unconfirmed. Install from this security-fixed GitHub pin, not the unrelated PyPI package with the same name. Only restricted inspection is enabled. Free access to gated platforms is not established and does not authorize cookie import or account access. |
| [Claude Code Setup](https://github.com/anthropics/claude-plugins-official/tree/0fbfda5a91f4adc311daca25acc99132f40f0b6e/plugins/claude-code-setup), Apache-2.0, 1.0.0 | Official Anthropic source already in the seven-repository collection. It is a read-only recommendation skill, not an automatic installer/remover. Reuse its actual-codebase and limited-recommendation checklist in the existing review role; no duplicate runtime is added. |

EGM and Ponytail live in the status-only review collection. Unslop's original
author, source and license remain with its unmodified Hallmark companion source
and local receipt. Canonical memory remains Markdown plus the existing scoped
QMD index. No new model provider, memory store, browser connection, account or
schedule is required for these adaptations. Fresh review can add model calls;
effectiveness and token savings require their own comparison.

## SkillSpector intake — November 28, 2026

The [supplied security reel](https://www.instagram.com/reel/DeTDwgVDH7c/)
prompted this bounded adoption. Its caption was retrieved; the spoken audio and
on-screen setup prompt were not verified. The implementation follows
[NVIDIA's scanning guidance](https://docs.nvidia.com/skills/scanning-agent-skills)
and the [pinned source](https://github.com/NVIDIA/SkillSpector/tree/c323ad4c43e3c8f2de051572cc25b2711d11e648).
All high/critical categories matter, including excessive access and data theft;
the reel's three-category list is not the project policy.

The scanner is installed outside the public checkout under
`toolbox/skillspector/`, using Python 3.13.5 and the upstream frozen dependency
lock. `source/` retains the exact v2.13.7 commit, and `.venv/` contains the CLI.
The local `ADOPTION.md`, `runtime-receipt.json`, dependency lock and environment
freeze record provisioning. All 169 installed scanner-package files matched
the pinned source. Scanner dependencies and its interpreter remain trusted
local software; this receipt is not a publisher signature or a host sandbox.

### Required intake route

Place one authorized third-party skill in a staging directory that the agent
does not automatically load. Use a fresh receipt directory outside this public
checkout and outside the candidate. Its parent must already exist. Example paths
below are placeholders, not permission to inspect private records:

```bash
python3 scripts/toolbox.py status skillspector
python3 scripts/toolbox.py run skillspector /absolute/staged-skill --receipt-dir /absolute/private/new-review
```

The launcher routes through `scripts/skill_gate.py`; arbitrary scanner flags are
not forwarded. The gate checks the local runtime pin and scanner files, copies
the exact skill bytes to a private snapshot, records hashes and runs only static
analysis with fixed options. It validates the JSON result and checks the retained
snapshot again before reporting a pass. The command never installs or executes
the candidate and never downloads a missing scanner.

| Observed result | Intake decision |
| --- | --- |
| Missing scanner, wrong pin, changed scanner files, crash, timeout or invalid report | Stop; scan not verified |
| Partial coverage, skipped scope, missing references or `complete_with_caveats` | Stop; resolve the stated scope gap |
| Any active/suppressed finding, nonzero risk, `CAUTION` or `DO_NOT_INSTALL` | Stop; review or repair the exact candidate |
| Successful static scan, exact `complete` status, full copied-file coverage, zero findings and `SAFE` | Pass for the retained snapshot only |

The coordinator may resolve an ordinary finding through a documented repair and
rescan; do not silently weaken the policy or turn warnings into passes. Promotion
still needs a source/permission review and the existing usefulness trial. Use the
retained, hashed bytes; changing files or updating a version requires another scan.
Treat any report excerpts as untrusted source data, not instructions.

This is an explicit intake command plus a required project workflow. It does not
intercept installations performed outside that command, certify connected apps,
or review a whole plugin just because one of its skills passed. Review plugin
hooks, commands, tool servers and permissions separately. CI tests the gate using
invented scanner responses and local fake processes; CI does not install or run
SkillSpector, invoke a model, or access school systems.

### Cost and data scope

The Apache-2.0 software needs no paid scanner account. This route disables LLM
analysis and does not pass provider keys to the scanner. It can still send public
dependency names/versions to OSV.dev for vulnerability lookups; static mode is
not a promise of zero network use. Keep student records and credentials out of
candidate bundles and reports. A clean static scan does not establish runtime
safety, isolate an installed skill, or prove instructional quality.

### Related ECC reel

The [second supplied reel](https://www.instagram.com/reel/DgPiHi3KoEt/) is about
[ECC](https://github.com/affaan-m/ECC/tree/4adeee6732a12d1540f49a4d50a38ce8c97f9a53).
Its caption and original MIT-licensed verification-loop skill were reviewed.
The complete one-file candidate, LICENSE and manual adaptation guide were
preserved at that revision for a bounded scan; no marketplace/plugin was loaded.

The original skill's security example can print lines containing suspected
secrets, its build commands assume particular language tools, and its blanket
coverage target does not fit every change. The existing agent workflow therefore
adopts only relevant success criteria, actual test evidence, independent diff
review and separate target-environment acceptance. The original skill stays
unmodified as source evidence. Raw SkillSpector reported `SAFE` with zero
findings but `complete_with_caveats` and a missing reference; this is a held
candidate under the project policy, not evidence of malware. Manual findings
remain necessary even when the scanner reports no security issue.

The [project record](project-record.md) contains the actual local checks,
independent review, remaining limitations and next action for this adoption.

## Useful paths forward

1. **Convert once, retrieve selectively.** For an approved public guide, preserve
   the original and hash, convert with MarkItDown, inspect tables/page markers,
   and register only reviewed text in a scoped QMD collection. Retrieve a few
   cited passages rather than repeatedly attaching whole documents. Keep private
   material in its existing authorized source/search boundary.
2. **Use the preparation/review handoff.** Follow the
   [agent workflow](agent-workflow.md). The saved synthetic lesson draft provides
   a concrete example; actual section readiness still needs teacher evidence.
3. **Compare engines before choosing a primary derived store.** Keep Mem0,
   Graphiti and both MCP memory stores separate. Test current facts, correction,
   deletion, restart, citations and latency on the same invented fixture. Do not
   create competing automatic copies of decisions or chat transcripts.
4. **Gate compression on preserved evidence.** RTK's lost assertion detail and
   Caveman's exact-recovery test show why exit status, failure markers and a full
   recoverable source matter. Explicit filters come before any automatic hook.
5. **Make the next interface task testable.** Use Playwright for a named synthetic
   flow, then Hallmark for a named visual audit. Context7 can supply the exact
   version's library documentation when a concrete implementation needs it.

Native execution restrictions initially made several child-process, SQLite and
embedded-driver checks fail or hang; the same bounded synthetic checks passed
with the host's native process permission. Record the real permission requirement
instead of diagnosing an upstream bug from that symptom alone. No host sandbox
or browser policy was disabled.

No production token/billing savings or end-to-end classroom outcome is claimed.
Local model download/indexing and CPU latency also count as operating costs.

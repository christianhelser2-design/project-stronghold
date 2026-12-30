# Project Stronghold

A small foundation for consistent K–8 art lesson preparation and classroom
organization. The goal is less repeated planning and clearer next actions.

**This is a public repository. Use invented examples only.** Keep actual student
records and school operations in approved private systems. Read the
[privacy boundary](docs/privacy.md) before adding anything.

## Start here

1. Open the [lesson-readiness prompt](prompts/lesson-readiness.md) or
   [room-reset prompt](prompts/room-reset.md).
2. Try it manually with the matching file in [examples](examples/).
3. Review the result for usable steps, honest unknowns and a clear finish.
   Record an improvement only when the trial reveals a real problem.

Use [the task routes](docs/agent-workflow.md#choose-the-checks-for-this-task)
to distinguish planning drafts, resource releases, prompt changes and skill intake.

The JSON agent profiles are **disabled configuration templates**, not installed
or running agents. No model API, account connection, scheduling or paid service is
required for this starter. This repository does not run a classroom application.

Optional development tooling: [Ruflo for Codex](docs/ruflo.md) is configured at
project level with a pinned version. It supports repository development; the
classroom profiles above remain disabled. [Instagram research notes](docs/instagram-notes.md)
separate useful public tutorials from unverified promotional claims.

## Resume with less context

Start with the [development memory index](docs/brain-index.md), then retrieve only
the relevant public passages:

```bash
python3 scripts/recall.py "Ruflo installation" --max-chars 2000
```

The command returns bounded excerpts with file/line citations using Python only.
It reads current approved Markdown files each time; no embedding service or model
call is required. See the [toolbox review](docs/toolbox-review.md) for candidates
worth evaluating when a specific gap appears.

The [adoption record](docs/adoption.md) now covers all reviewed local frameworks,
their tested limits and viable next workflows. Use `python3 scripts/toolbox.py
status` for inert presence checks and [the agent workflow](docs/agent-workflow.md)
for source, preparation, implementation and review roles.

## Get a short briefing

Use the [on-demand briefing](docs/briefing.md) for **Now / Next / Blocked / Sources**:

```bash
python3 scripts/briefing.py --input examples/briefing.synthetic.json --max-chars 2000
```

The example is wholly invented. For real work, an assistant checks the named
authoritative records and assembles a small snapshot outside this public
checkout. The formatter preserves citations, dates and uncertainty; it does not
fetch accounts or update records. A snapshot is a dated handoff, not a live feed.

## Run the checks

For repository and hosted-site changes, the assistant follows the
[automatic security audit](docs/security-audit.md). Existing CI checks public
source; the assistant collects bounded private site observations during the
authorized task and reports findings without a separate owner-run command.

For changed teaching or web resources, follow the
[resource review contract](docs/working-guide.md#resource-review-before-release).
It extends the existing prompts and case record with six explicit review domains,
exact revisions, evidence and honest unknowns. The local validator checks the
record's structure; it does not inspect a site or certify compliance. No new
service, active agent or schedule is added.

Requires Git and Python 3.11 or newer. No third-party Python packages are needed.
From the repository folder:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

The checks inspect candidate files,
parse Python and JSON, validate template contracts, check local Markdown links,
and flag selected private paths, links and credential patterns. Tests exercise
both valid examples and failures. They never call an AI model or school system.

GitHub Actions runs the same commands on pushes and pull requests. A green check
is evidence about these checks only; it is not a privacy guarantee or a classroom
trial. Review the diff **before** pushing: a public CI failure is already public.

## Visual accuracy checks

For a photo, ruler or size label that may not match the instructions, use the
[visual accuracy gate](docs/visual-accuracy.md). A zero-dependency synthetic trial
and scoped regression checks are included; optional real-PDF comparison is local
and requires separately installed PyMuPDF. Keep actual classroom PDFs and reviewer
anchors outside this public repository.

For an offline side-by-side **Visual Proof review sheet**, use
[Visual Proof](docs/visual-proof.md). It adds photo crops, a synthetic diagram,
measurement evidence and a US Letter print-check bar, while keeping physical
scale and teacher approval separate. Private outputs never belong in this repo.

## Where things belong

| Location | Purpose |
| --- | --- |
| `prompts/` | Two reusable, source-aware planning prompts |
| `agents/` | Disabled draft-only profiles pointing to those prompts |
| `config/` | Safe project defaults; no credentials or private source IDs |
| `examples/` | Wholly invented inputs, never anonymized real records |
| `docs/` | Privacy, working instructions and this starter's project record |
| `scripts/`, `tests/` | Local validation and regression checks |
| `.github/` | Validation workflow and pull-request checklist |

See the [working guide](docs/working-guide.md) for changes and recovery, and the
[project record](docs/project-record.md) for scope, evidence and the next milestone.

## Build on it carefully

The first useful step is a manual prompt trial, followed by a small revision.
Classroom agent execution needs a separately chosen runtime, access controls, cost
limits and tests. School integrations need approved data handling and verified
permissions. No grades, family messages, workbook synchronization, deployment or
scheduled tasks are implemented here.

No redistribution license has been selected. Public visibility alone does not
grant permission to reuse third-party curriculum, student art or private documents.

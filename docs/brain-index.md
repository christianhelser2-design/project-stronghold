# Stronghold development memory

Resource review checked 2026-11-28; older tooling facts retain dates
in their source records. Check the actual branch and PR before acting.

## Current facts

- Stronghold is a Python/Markdown preparation starter. Both classroom profiles
  remain disabled; the assistant workflow uses explicit tasks.
- [Resource review](working-guide.md#resource-review-before-release) extends the
  existing prompts with six domains, revision/evidence fields and explicit unknowns.
  Its local checker validates records only; no site audit or approval is automated.
- The [on-demand briefing](briefing.md) formats a checked snapshot as
  Now / Next / Blocked / Sources, with status, dates and citations. It performs
  no account lookup or source write and fails rather than truncating evidence.
- Ruflo 3.80.9 is pinned. The [toolbox evidence](adoption.md) records Hallmark,
  17 registered entries and restricted Hermes v0.23.4 inspection; Hermes inference
  is unconfigured. Package presence is separate from tested capabilities.
- [References](adoption.md) support selective design, setup and fresh-context review.
- [Adoption evidence](adoption.md) records tested capabilities. Memory engines
  use separate public-test stores; private operations stay outside these caches.
- The first real source workflow is complete: official NGA Monet PDF preserved,
  converted, retrieved and used for an independently reviewed looking draft.
  Use the default source workflow in the working guide for the next relevant task.

## Retrieve only what this task needs

```bash
python3 scripts/recall.py "Ruflo installation" --max-chars 2000
```

Open the cited source before relying on it. No-match does not establish absence.
Recall reads approved public Markdown only, not private or runtime records.

| Question | Authoritative project source |
| --- | --- |
| What can be published? | [Privacy boundary](privacy.md) |
| What works, failed or was verified? | [Dated project record](project-record.md) |
| How do we resume and maintain memory? | [Working guide](working-guide.md) |
| Which tools should we add? | [Toolbox review](toolbox-review.md) |
| What is installed and how do agents use it? | [Adoption](adoption.md), [agent workflow](agent-workflow.md) |
| How is Ruflo configured or removed? | [Ruflo setup](ruflo.md) |

Refresh facts and append evidence once at a verified task boundary. Keep this
index under 2,500 characters and private records/links outside GitHub.

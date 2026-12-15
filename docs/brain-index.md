# Stronghold development memory

Updated 2026-12-15 America/Detroit. Recheck branch, tool presence and live PR state.

## Current facts

- [Visual QA](visual-accuracy.md) requires caption evidence and fixed targets.
  Check CI and review before merge. Both profiles remain disabled.
- [Scoped corrections](working-guide.md#scoped-correction-and-success-checks)
  separate decisions, inferred preferences and temporary conditions; preserve
  accepted features and distinguish saved instructions from actual use.
- [Resource review](working-guide.md#resource-review-before-release) adds six
  domains, revision/evidence fields and unknowns to existing prompts. Its checker
  validates records; it does not automate a site audit or approval.
- The [briefing](briefing.md) formats checked evidence as Now / Next / Blocked /
  Sources without account lookups or source writes.
- Toolbox: 18 entries; Ruflo 3.80.9; Hermes inference unconfigured. Check
  [dated evidence](adoption.md) and actual presence before use.
- [SkillSpector intake](adoption.md#skillspector-intake--november-28-2026) uses
  pinned v2.13.7 and strict static snapshot checks. Missing, failed, caveated or
  flagged scans stop promotion. It is not a universal install hook or sandbox.
- [Agent workflow](agent-workflow.md) routes five teacher requests through two
  prompts, with proportionate draft, resource, prompt and intake checks.
  The ECC skill and plugin remain inactive.
- The [working guide](working-guide.md) covers source preservation and tested public
  recovery. Retrieval needs this index and original-source reads; text size is not
  token savings.

## Retrieve only what this task needs

```bash
python3 scripts/recall.py "skill intake" --max-chars 2000
```

Open cited sources; no-match is not absence. Recall searches approved public Markdown.

| Question | Authoritative source |
| --- | --- |
| What can be published? | [Privacy boundary](privacy.md) |
| What worked or remains blocked? | [Project record](project-record.md) |
| How do we resume and retain evidence? | [Working guide](working-guide.md) |
| Which tools address a demonstrated gap? | [Toolbox review](toolbox-review.md) |
| How are skills reviewed and tools used? | [Adoption](adoption.md), [agent workflow](agent-workflow.md) |
| How is Ruflo configured or removed? | [Ruflo setup](ruflo.md) |

Refresh this index and append evidence once at a verified boundary. Keep this
under 2,500 characters; never copy private source links here.

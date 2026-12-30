# Stronghold development memory

Updated 2026-12-30 UTC. Recheck branch, tool presence and live PR state.

## Current facts

- [Security audit](security-audit.md) runs scoped assistant checks during source
  and site work. CI stays offline; private reports stay outside source.
  Missing evidence remains unverified; no scheduler is added.
- [Visual QA](visual-accuracy.md) reports page edits and correction steps.
  Check CI/review before merge. Both profiles remain disabled.
- [Scoped corrections](working-guide.md#scoped-correction-and-success-checks)
  separate decisions, inferred preferences and temporary conditions; preserve
  accepted features and distinguish saved instructions from actual use.
- [Resource review](working-guide.md#resource-review-before-release) adds six
  domains, revision/evidence fields and unknowns to existing prompts. Its checker
  validates records; it does not automate a site audit or approval.
- [Briefing](briefing.md) formats cited evidence as Now / Next / Blocked / Sources.
- [Toolbox receipts](adoption.md) are dated: recheck actual presence before use.
- [SkillSpector intake](adoption.md#skillspector-intake--november-28-2026) pins
  v2.13.7. Missing, failed or caveated scans stop promotion; it is not a sandbox.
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

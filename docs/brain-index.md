# Stronghold development memory

Verified 2026-11-29 UTC. Public context; tool receipts are dated.
Recheck branch, local presence and live PR state.

## Current facts

- Stronghold is a Python/Markdown preparation starter. Both classroom profiles
  remain disabled; assistant work uses explicit tasks.
- [Resource review](working-guide.md#resource-review-before-release) adds six
  domains, revision/evidence fields and unknowns to existing prompts. Its checker
  validates records; it does not automate a site audit or approval.
- The [briefing](briefing.md) formats checked evidence as Now / Next / Blocked /
  Sources without account lookups or source writes.
- The toolbox registry has 18 entries; Ruflo is pinned to 3.80.9. Hallmark and
  Hermes have dated [adoption evidence](adoption.md); Hermes inference is
  unconfigured. Run `python3 scripts/toolbox.py status` before relying on presence.
- [SkillSpector intake](adoption.md#skillspector-intake--november-28-2026) uses
  pinned v2.13.7 and strict static snapshot checks. Missing, failed, caveated or
  flagged scans stop promotion. It is not a universal install hook or sandbox.
- [Agent workflow](agent-workflow.md) routes five teacher requests through two
  prompts, with proportionate draft, resource, prompt and intake checks.
  ECC habits are selective; its original skill and plugin remain inactive.
- The [working guide](working-guide.md) covers source preservation and the tested
  public recovery fallback. Three retrieval trials found that the current index
  plus original-source reads remains essential; smaller text is not token savings.

## Retrieve only what this task needs

```bash
python3 scripts/recall.py "skill intake" --max-chars 2000
```

Open cited sources; no-match does not prove absence. Recall searches approved
public Markdown only.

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

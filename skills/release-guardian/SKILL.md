---
name: release-guardian
description: Review an exact shared resource or software release for evidence gaps, privacy, security, accessibility, rights, legal applicability, functionality and instructional integrity. Use before a consequential release, not for an ordinary planning draft.
---

# Release Guardian

Use the existing resource-review contract and Guardian tools. No new service,
credentials, scheduled job or autonomous publication. Public repository examples
must be fictional from scratch. Keep real reviews and source/evidence private.

## Intake and routing

The coordinator establishes artifact, exact revision, audience, jurisdiction,
data flows, AI/vendor use, authorization and bounded inspection scope. Select
education for school/K–12 work (including staff tools with education data).
Select AI used when uncertain until vendor/data-flow facts resolve the question.
Never narrow profiles to make a review pass. Block materially unknown scope.
For print-only artifacts, document inspected inapplicability and retain the
existing manual accessibility obligation. Keep routine drafting proportionate.

Use these four bounded role designs, in the existing assistant review workflow:

| Role | Inputs and task | Tools and limits | Handoff and acceptance |
| --- | --- | --- | --- |
| Coordinator | Exact revision, audience, scope, intended action; assign checks and reconcile evidence | Read approved project records; prepare scaffold; no publishing or sharing | One review record with owners, scope, blockers and next action |
| Privacy and security reviewer | Inventory data, access, secrets, vendors, tracking and actual consent behavior | Approved local source/CI, approved browser only; no real student data, credentials or external uploads | Redacted evidence pointers and pass/fail/unverified for each relevant ID |
| Legal and accessibility reviewer | Review applicability, source-backed legal questions, IP, manual access and public claims | Primary authorities, approved legal research; manual keyboard/assistive-tech and asset inspection; no legal clearance or data transfer | Specific findings, cited sources, observed tests, gaps and authorized human escalations |
| Independent release reviewer | Recheck exact final revision, test results, audience, scope and evidence consistency | Fresh review separate from implementer; existing validator and Guardian gate; no release authority | Independent receipt, blockers, rollback, or ready for separate human decision |

These roles are instructions for manually invoked assistants or a future approved
runtime, not installed, enabled, scheduled or independently executed agents.
The coordinator may perform multiple drafting roles, but never self-certify
independence. If a fresh reviewer is unavailable, record unverified and hold.

## Prepare and check evidence

Generate a synthetic scaffold using:
```bash
python3 scripts/guardian_prepare.py --artifact "Fictional resource" --revision fictional-v1 --audience teacher --author fictional-author --checked-at 2026-12-09
```
Default scope includes education and AI overlays. Every check begins unverified
with no evidence and no independent reviewer. For actual work, create a real
review only in approved private storage, with actual scope and independently
observed evidence; never change a synthetic test into purported real evidence.
Use the same record format as the existing resource-review validator.

| ID | Existing domain | Required inspection |
| --- | --- | --- |
| security-credentials | privacy | Secrets, source, client bundles, logs and staged diff |
| security-access | privacy | Authentication, permissions and hidden data |
| privacy-data-flow | privacy | Data collected, transmitted, purposes and minimization |
| privacy-retention-deletion | privacy | Actual retention and deletion versus policy |
| third-party-processors | privacy | Vendor data flows, terms and approvals |
| tracking-inventory | tracking | Cookies, embeds, forms, network requests, storage |
| tracking-consent-observed | tracking | Actual requests before and after consent; applicability |
| accessibility-keyboard-manual | accessibility | Manual keyboard, focus, readable controls and accessible equivalent |
| accessibility-wcag-scope | accessibility | Applicable WCAG criteria, assistive-tech gaps and evidence |
| rights-asset-licenses | rights | Asset-specific provenance and permission for audience |
| rights-code-licenses | rights | Dependency/license and notice obligations |
| legal-policy-accuracy | privacy | Actual practices match policy and notices |
| legal-claims-substantiation | rights | Support for public and AI claims |
| functionality-critical-flows | functionality | Critical flows, errors, links and device behavior |
| instruction-content-match | instruction | Exact lesson, pacing, choice, visuals, materials, cleanup and re-entry |

Education overlay: education-ferpa, education-coppa, education-michigan,
education-district-authorization (privacy). AI overlay: ai-vendor-processing,
ai-training-data (privacy), ai-output-rights (rights). Applicability decisions
need evidence and reason. Credential, access, data-flow and manual accessibility
checks cannot be waived. Never hide a failed or unknown check. Record exact
revision, criterion, method, status, evidence, reason, owner and next action.

```bash
python3 scripts/guardian_gate.py --input /approved/private/review.json --artifact "Exact artifact" --revision exact-revision --profile education --ai-used yes
```
Exit 0 means the recorded checks are complete for a separate human decision;
1 means blocked; 2 means malformed/unavailable input. No website was audited
by the command. Recheck evidence truth, scope and independent reviewer. Do not
grant publication authority or infer legal compliance from a pass.

## Public legal source map

Check current primary sources and applicability before relying on any finding:
[FERPA](https://studentprivacy.ed.gov/FERPA),
[FTC COPPA](https://www.ftc.gov/business-guidance/resources/complying-coppa-frequently-asked-questions),
[2025 COPPA rule](https://www.federalregister.gov/documents/2025/04/22/2025-05904/childrens-online-privacy-protection-rule),
[Michigan student data law](https://www.legislature.mi.gov/Laws/MCL?objectName=mcl-388-1295),
[DOJ Title II web guidance](https://www.ada.gov/resources/small-entity-compliance-guide).
These are starting points, not legal advice or authority to collect data.
The district and qualified counsel determine applicable legal approval;
do not automatically deploy policy text.

## Verification and recovery

Run the existing repository validator and unittest suite; inspect complete
diff and exact final revision. Keep evidence in the existing approved case.
Separate synthetic, local, hosted and live results; record unknowns. Revert a
bounded candidate through a reviewed PR if needed; retain the prior usable
version. Never merge or publish without separate applicable authorization.

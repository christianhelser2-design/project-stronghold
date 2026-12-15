# Visual Proof — bounded image/measurement review

**Status:** optional offline review utility; not a classroom app, autonomous agent, publication gate or physical measuring instrument. Builds on [visual accuracy](visual-accuracy.md) without changing the two lesson prompts or disabled profiles.

## What the teacher sees

- Before/after evidence side by side, with written requirement, ruler-to-object measurements, and a **FAIL / PASS / UNVERIFIED** distinction.
- Scope-preservation summary: changes outside the approved PDF picture or to extracted instructions remain blockers.
- One-inch CSS print check bar, plus explicit **physical print-scale and material checks not done** labels. Printing the bar does not prove the diagram or object is to scale.
- Offline single-file HTML. No external requests, fonts or scripts. It uses native browser `details` for evidence; the result is **never auto-approved for classroom distribution**.

## Review a correction

Use Original and Correction to switch views in place. The checklist flags
missing phrases, changed text pages and unexpected pixel counts by page at
2× rendering. A signed length adjustment refers to the illustration. Verify
ruler marks first. This detector is limited to a selected green object.

For automated callers, put `--strict` before `pdf-pair` or `fixture` to
return code 1 when the saved report is blocked. Code 2 indicates an input
or execution error. Without this flag, a written report returns 0 even when
blocked. Use a separate output path to preserve inputs.

## Reproduce with invented input (no extra packages)

```bash
python3 scripts/visual_proof.py fixture \
  examples/visual_accuracy.synthetic.json \
  --out /tmp/stronghold-visual-proof-demo.html
```

Expected: simulated 3-in image **FAIL**, simulated 4-in corrected image **PASS**, PDF preservation **NOT CHECKED**, overall status **BLOCKED**. Open the HTML locally; the vector sketches are **fictional diagrams**, not photographs. Run `python3 -m unittest discover -s tests -v` for regression checks.

## Private PDF review (local only)

Install PyMuPDF only in an authorized local review environment, outside this public starter. The input config has a 1-based page, explicit allowed-change rectangle and photo ROI in PDF points, required written phrases, expected inches, tolerance and reviewer-verified ruler tick positions in 2× render pixels. See [visual accuracy](visual-accuracy.md) for the existing configuration contract.

```bash
python3 scripts/visual_proof.py pdf-pair \
  --before /approved/private/original.pdf \
  --after /approved/private/candidate.pdf \
  --review-json /approved/private/anchors.local.json \
  --out /approved/private/proof.html
```

The file **embeds the selected PDF pictures**. Treat the HTML as just as private as its source PDF. Do not commit it, attach it to a public issue, copy the reviewer-anchor config into `examples/`, or serve it from an open URL.

## Accept only the supported result

The report marks **READY FOR HUMAN REVIEW** only if a defect was reproduced, the candidate agrees with the verified ruler anchors, the page text contract passes, the PDF preservation check passes, and the PDF auditor's own overall status passes. Otherwise it marks **BLOCKED**. Even when ready for review, the teacher still must inspect the image/caption, print at actual size, measure the physical cut and dry-fit the project. If a ruler has no independently verified marks, mark **UNVERIFIED**. Matching generated graphics are not physical calibration.

## Integrations to evaluate separately

- **Playwright + axe-core:** use the existing Playwright workflow for a safe invented web page first. Add `@axe-core/playwright` only after exact-version dependency/security review. Compare an unlabeled button with a labeled one, check keyboard navigation and an actual browser render. Automated findings cannot certify complete accessibility.
- **Betterleaks:** evaluate one pinned, reviewed CLI *offline on invented secret-like strings only*; keep network credential validation, external identity analysis, remediation/revocation and auto-hooks **off**. It is an additional scanner, not a replacement for Stronghold's privacy review.
- **Skillland:** review validator source and pin before running read-only checks on an invented `SKILL.md`. Keep existing SkillSpector *security* intake; a high structural score does not authorize installing or running third-party skills.

None of these optional tools is installed, enabled or scheduled by this document. Do not add recurring agents or compete with the existing Stronghold QA owner. Revisit an integration only after recorded benefit, cost, original license and security/permissions evidence.

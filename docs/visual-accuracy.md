# Visual accuracy gate — reviewed synthetic example

**Purpose.** Check that a visual instruction agrees with the words beside it, then confirm a scoped image correction preserved everything else. This catches the failure class “caption says four inches; photo illustrates three.” It supplements, and does not replace, a teacher's print-view review.

## Four small gates

1. **Written specification.** Write down expected dimension, units, tolerance and the exact step/page. Verify the source instruction before changing a drawing.
2. **Visual scale.** A reviewer locates the ruler's *visible* zero and one-inch marks, checks label direction and evenly spaced ticks, and selects the object region. The checker measures the object's color-selected length relative to those marks. Missing or unverified ruler anchors means `UNVERIFIED`, never `PASS`. Invalid numeric anchors, including NaN or infinity, are rejected instead of silently passing.
3. **Scope preservation.** Render *every* page of old and candidate PDFs identically. Require unchanged text and no changed pixels outside the explicitly allowed page/photo rectangle. A passing same-text check alone is not sufficient.
4. **Final rendered review.** Compare the corrected page at typical screen/print size, verify captions and object ends, test print legibility, and record the remaining physical-scale uncertainty. Teacher approval is required before distributing a new version or publishing repository changes.

## Run public synthetic regression checks

```bash
python3 -m unittest discover -s tests -v
python3 scripts/visual_accuracy.py fixture examples/visual_accuracy.synthetic.json
```

The invented example should show `before=FAIL` (3 in) and `after=PASS` (4 in). These commands use the Python standard library only and are suitable for the existing default suite. See `examples/visual_accuracy.sample-output.json` for the recorded demonstration result.

## Run a private PDF pair locally (optional)

Requires **PyMuPDF**, installed in the local review environment; do not make it a mandatory dependency for all Stronghold users.

```bash
python3 scripts/visual_accuracy.py pdf-pair \
  --before /private/path/original.pdf \
  --after /private/path/proposed.pdf \
  --review-json /private/path/review-anchors.local.json \
  > /private/path/audit-result.json
```

Keep `review-anchors.local.json`, original/corrected PDFs, and the real audit output **outside this public repository**. The private review configuration includes 1-based page number, expected length, tolerance, color-selection ROI, allowed image-change rectangle, required text fragments, and reviewer-verified ruler tick positions from a 2x rendering. `pdf-pair` uses a narrow green-object detector: to test a different visual, adapt the detector or provide a separate reviewer-verified implementation instead of claiming generic image understanding.

> **Key limitation:** pixels on a generated photoreal illustration can be consistent with ruler marks but cannot prove a real object will physically measure four inches, or that a generated ruler is truly calibrated. Print at 100%, use a real ruler for the student's actual cut, and seek a genuine physical test before claiming classroom readiness.

Set `required_page_text` to a nonempty list of exact phrases from the step,
such as `["Cut to 4 inches"]`. Missing or blank entries stop the audit.
Inspect the phrase in context during review. An automated substring match
cannot establish that a caption describes the correct picture.

## Acceptance criteria and release boundary

- Failure is detected in an intentionally incorrect **synthetic** case; the corrected synthetic case passes using the same expected dimension and tolerance.
- The known bad real image fails only in the **private** evidence report; the replacement image passes under the same contract.
- Only the requested picture on the requested page changes. Other pages must render pixel-for-pixel identically, and all extracted instruction text must remain unchanged.
- Any measurement whose ruler marks are not visually verified is `UNVERIFIED`, not “approved.”
- Human review explicitly checks image text, visual transitions, safety and physical practicality; no camera photo means no physical-scale claim.
- Do not publish PDFs, source imagery, private review configs, real school/student details, or sensitive links in the public repo. Keep approval/rollout evidence in the existing authorized private case.
- **Release gate:** keep changes in a reviewed pull request until the repository validator, full unit suite and public-content diff are checked. No classroom PDF or real screenshot belongs in this public repo. A merged method is not proof that generated art is measured accurately without reviewer-verified anchors. No automated agents, video generators, paid renderers, or third-party skill intake are needed.

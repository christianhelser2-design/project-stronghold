#!/usr/bin/env python3
"""Generate an offline, human-reviewable Stronghold visual proof sheet.

Stdlib-only for fictional coordinate fixtures. Optional local PyMuPDF is used
for private before/after PDF crops. Never uploads or makes network requests.
This report is *not* physical calibration or authorization to publish.
"""
import argparse
import base64
from html import escape
import json
from pathlib import Path
import sys
from typing import Any

from visual_accuracy import audit_pdf_pair, evaluate_anchors, review_fixture


CSS = """
:root{color-scheme:light;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;
  color:#1c2b32;background:#f1f3f1}
*{box-sizing:border-box}body{margin:0}main{max-width:1040px;margin:0 auto;padding:28px 22px 60px}
h1,h2,p{margin-top:0}h1{font-size:clamp(1.7rem,4vw,2.5rem);line-height:1.08;margin-bottom:12px}
h2{font-size:1.05rem;margin:0 0 10px}p{line-height:1.5}.eyebrow{font-size:.77rem;
  font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:#3d6059}
.lead{max-width:70ch;color:#4c5b5d}.status{border-radius:999px;background:#dbe8df;
  display:inline-block;padding:7px 12px;font-weight:750;letter-spacing:.01em}
.status.blocked{background:#fae3d9;color:#8b3024}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:24px 0}
.card{background:white;border:1px solid #dce3de;border-radius:18px;overflow:hidden;
  box-shadow:0 2px 8px #24383208}.card-body{padding:17px}.ribbon{font-size:.72rem;font-weight:800;
  letter-spacing:.12em;text-transform:uppercase;color:#4a5b60;margin-bottom:6px}
.measure{font-size:2.0rem;font-weight:850;line-height:1.2;letter-spacing:-.04em}
.measure small{font-size:.95rem;font-weight:500;letter-spacing:0}.visual{padding:12px;
  background:#e8eee9;display:flex;align-items:center;min-height:220px;justify-content:center}
.visual img{display:block;max-width:100%;height:auto;border-radius:6px;border:1px solid #bdc7c4}
.visual svg{width:100%;height:auto}.good{color:#27603d}.bad{color:#953527}
.note{background:#fff8e8;border-left:4px solid #bb7d28;padding:12px 16px;border-radius:4px;
  margin:20px 0}.facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.fact{background:white;border-radius:12px;border:1px solid #dce3de;padding:12px}
.fact b{display:block;font-size:.86rem;margin-bottom:5px}.fact span{font-size:1rem;font-weight:800}
.small{font-size:.83rem;color:#546467}details{margin-top:16px;background:white;
  border:1px solid #dce3de;border-radius:10px;padding:12px}
summary{font-weight:750;cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere}.cal{display:inline-block;width:1in;border-bottom:3px solid #263d40;
  margin-left:9px;vertical-align:middle;position:relative;height:14px}
.cal:before,.cal:after{content:'';position:absolute;bottom:-8px;height:14px;border-left:2px solid #263d40}
.cal:before{left:0}.cal:after{right:0}.review{font-size:.9rem;line-height:1.7}
.actions{background:white;border-left:5px solid #397569;padding:14px 20px;margin-top:16px}
.actions ol{margin:0;padding-left:20px}.actions li{margin:5px 0}
main{overflow-wrap:anywhere}.compare{min-inline-size:0;background:white;padding:16px;border-radius:16px}
.compare label{display:inline-block;padding:10px 14px;cursor:pointer;border-radius:10px}
.compare input:checked+label{background:#215246;color:white}
.compare input:focus-visible+label{outline:3px solid #b45f13}
.compare .visual{display:none;margin-top:10px}
#old:checked~.original,#new:checked~.candidate{display:flex}
@media print{.compare{display:none}}
@media(max-width:620px){.grid,.facts{grid-template-columns:1fr}main{padding:20px 12px 40px}}
@page{size:letter;margin:.4in}
@media print{main{max-width:none;padding:0}.card,.fact{break-inside:avoid;box-shadow:none}
  details{display:none}.note{background:white}.visual{min-height:0}}
"""


def _safe(s: Any) -> str:
    return escape(str(s), quote=True)


def report_outcome(before: dict, after: dict, preservation: dict) -> str:
    """A candidate with matching numbers is never automatically released."""
    return ('READY FOR HUMAN REVIEW' if before.get('status') == 'FAIL'
            and after.get('status') == 'PASS'
            and preservation.get('status') == 'PASS' else 'BLOCKED')


def audit_outcome(results: dict[str, Any]) -> str:
    """Use structured verdicts only; never guess from rendered text or case names."""
    contract = results.get('page_text_contract')
    if (not isinstance(contract, dict) or contract.get('status') != 'PASS'
            or results.get('overall') != 'PASS'):
        return 'BLOCKED'
    return report_outcome(results['before'], results['after'], results.get('preservation', {}))


def render_schematic(case: dict[str, Any], name: str) -> str:
    """Generate a diagram, *not* a photo, of reviewer-provided numbers."""
    z = float(case['ruler_zero_px']); one = float(case['ruler_one_px'])
    left = float(case['object_left_px']); right = float(case['object_right_px'])
    # Inputs are validated in evaluate_anchors before this function is called.
    tick = one - z
    max_units = max(float(case['expected_inches']) + .5, (right-z)/tick+.5, 4.5)
    span = max_units*tick
    def pos(x): return round(58 + (float(x)-z)*600/span,2)
    leftx, rightx = pos(left), pos(right)
    tick_count = min(20,int(max_units)+1)
    ticks = ''.join(
        f'<line x1="{pos(z+i*tick)}" y1="115" x2="{pos(z+i*tick)}" y2="{128 if i%2==0 else 123}" '
        f'stroke="#253c40" stroke-width="2" />'
        f'<text x="{pos(z+i*tick)}" y="148" text-anchor="middle" font-size="14" fill="#253c40">{i} in</text>'
        for i in range(tick_count)
    )
    label = _safe(name)
    return (f'<svg viewBox="0 0 740 210" role="img" aria-label="Invented {label} ruler diagram; not a photograph" '
            f'xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="740" height="210" fill="#f5f7f3" rx="12" />'
            f'<text x="34" y="33" font-size="13" fill="#566566">FICTIONAL COORDINATES · NOT TO PHYSICAL SCALE</text>'
            f'<rect x="{leftx}" y="58" width="{max(0,rightx-leftx)}" height="36" rx="12" fill="#5e9873" stroke="#285943" stroke-width="2" />'
            f'<text x="{(leftx+rightx)/2}" y="82" text-anchor="middle" font-size="14" font-weight="700" fill="white">object</text>'
            f'<line x1="58" y1="115" x2="662" y2="115" stroke="#253c40" stroke-width="3"/>'
            f'{ticks}'
            f'<line x1="{leftx}" y1="45" x2="{leftx}" y2="103" stroke="#a8432b" stroke-width="2" stroke-dasharray="4 4" />'
            f'<line x1="{rightx}" y1="45" x2="{rightx}" y2="103" stroke="#a8432b" stroke-width="2" stroke-dasharray="4 4" />'
            f'</svg>')


def _image_or_diagram(case: dict, which: str, images: dict[str, str]) -> str:
    uri = images.get(which)
    if uri is not None:
        if not uri.startswith('data:image/png;base64,'):
            raise ValueError('images must be explicit embedded PNG data URIs')
        return f'<img alt="Local cropped PDF illustration, {which}; verify ruler marks against actual instructions" src="{_safe(uri)}" />'
    return render_schematic(case[which],which)


def next_steps(results: dict) -> list[str]:
    """Translate audit evidence into specific checks without granting approval."""
    if audit_outcome(results) == 'READY FOR HUMAN REVIEW':
        return ['Compare the caption and ruler in both views. Print at 100% and check a real sample.']
    steps = []
    for key, label in [('before', 'Original'), ('after', 'Correction')]:
        if results[key]['status'] == 'UNVERIFIED':
            steps.append(f'{label} — verify the zero and one-inch ruler marks.')
    if results['before']['status'] == 'PASS':
        steps.append('Check the original file and crop. The reported defect was not reproduced.')
    item = results['after']
    if item["status"] == "FAIL" and 'zero_mark_misalignment' in item['reasons']:
        steps.append(f"Align the left edge to zero. Offset is {item['zero_offset_inches']:+g} in.")
    if item["status"] == "FAIL" and 'measurement_mismatch' in item['reasons']:
        delta = item['expected_inches'] - item['measured_inches']
        steps.append(f"Adjust the pictured length by {delta:+g} in to reach the target."
                     if delta else 'Check the unrounded length against tolerance.')
    if 'preservation' not in results:
        steps.append('Run the original and revised PDFs together to check captions and other pages.')
        return steps
    proof = results['preservation']
    for page, count in proof.get('outside_pixels_by_page', {}).items():
        steps.append(f'Page {page} — restore {count:,} changed pixels outside the approved area.')
    for page in proof.get('text_changed_pages', []):
        steps.append(f'Page {page} — restore the original wording or text order.')
    if proof.get('reason') == 'page_count_changed':
        steps.append('Restore the original page count and order.')
    elif proof.get('reason') == 'page_geometry_changed':
        steps.append(f"Page {proof['page']} — restore the original page dimensions.")
    elif proof.get('changed_pages') == []:
        steps.append('No visible change detected. Confirm the revised PDF and target page.')
    contract = results.get('page_text_contract') or {}
    for phrase in contract.get('missing_phrases', []):
        steps.append(f'Check the missing caption on the target page — “{phrase}”.')
    if not contract or not results.get('overall'):
        steps.append('Repeat the PDF audit to obtain all required verdicts.')
    return steps or ['Review the failed checks in the evidence below.']


def build_report(case: dict, results: dict, images: dict[str,str] | None=None) -> str:
    """Build a standalone offline report with an explicit human approval boundary."""
    imgs = images or {}
    before,after=results['before'],results['after']
    preservation=results.get('preservation',{'status':'NOT CHECKED'})
    outcome=audit_outcome(results)
    safe_json=_safe(json.dumps(results,indent=2,ensure_ascii=True))
    actions = ''.join(f'<li>{_safe(step)}</li>' for step in next_steps(results))
    views = {tag: _image_or_diagram(case, tag, imgs) for tag in ('before', 'after')}
    panels=[]
    for tag,label in [('before','BEFORE / KNOWN DEFECT'),('after','AFTER / CORRECTION CANDIDATE')]:
        item=results[tag]
        cls='good' if item['status']=='PASS' else 'bad'
        reasons=', '.join(item['reasons']) if item['reasons'] else 'No anchor mismatch detected'
        panels.append(f'''<section class="card" aria-label="{label}">
<div class="card-body"><div class="ribbon">{label}</div>
<h2>{_safe(item['status'])} · Ruler-to-picture consistency</h2>
<div class="measure {cls}">{item['measured_inches']:.3f} in <small>· target {item['expected_inches']:g} in</small></div>
<p class="small">{_safe(reasons)}. Tolerance ±{item['tolerance_inches']:g} in.</p></div>
<div class="visual">{views[tag]}</div></section>''')
    summary=f'<span class="status {"blocked" if outcome=="BLOCKED" else ""}">{_safe(outcome)}</span>'
    preservation_status=_safe(preservation.get('status','NOT CHECKED'))
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'" />
<title>Stronghold · Visual Proof</title><style>{CSS}</style></head><body><main>
<p class="eyebrow">Project Stronghold / visual quality</p><h1>See the mismatch. Keep the lesson.</h1>
<p class="lead">Case: <strong>{_safe(case.get('case','local visual review'))}</strong>. Compare picture measurements against the written requirement. The final approval is a teacher decision, not an algorithm.</p>
{summary}
<section class="actions"><h2>What to check next</h2><ol>{actions}</ol></section>
<div class="grid">{''.join(panels)}</div>
<fieldset class="compare"><legend>Switch views in place</legend>
<input type="radio" id="old" name="view" checked /><label for="old">Original</label>
<input type="radio" id="new" name="view" /><label for="new">Correction</label>
<div class="visual original">{views['before']}</div>
<div class="visual candidate">{views['after']}</div></fieldset>
<section aria-label="Review summary"><div class="facts">
<div class="fact"><b>Text + other pages preserved</b><span>{preservation_status}</span></div>
<div class="fact"><b>Actual paper print scale</b><span>NOT CHECKED</span></div>
<div class="fact"><b>Real-material build</b><span>NOT CHECKED</span></div></div></section>
<div class="note"><strong>Physical measurement NOT verified.</strong> Matching pixels do not prove the object is the stated size. Print at 100%, measure a real sample with a real ruler, and verify assembly before teaching.</div>
<p class="review"><strong>1-inch print test bar:</strong> <span class="cal" role="img" aria-label="nominal one-inch horizontal print line"></span><br />
<span class="small">This bar is one CSS inch. Printer or browser scaling can change it; verify the printed page with a physical ruler.</span></p>
<details><summary>View exact checker output and evidence limits</summary><pre class="small">{safe_json}</pre></details>
<p class="small">Offline report. No external scripts, fonts, images or requests. Review document ownership, image rights, and privacy before sharing this generated file. Never upload private page images to the public Stronghold repository.</p>
</main></body></html>'''


def _render_pdf_crops(before_pdf: str,after_pdf:str,config:dict) -> dict[str,str]:
    import fitz  # optional
    rect=fitz.Rect(config['allowed_change_rect_pdf'])
    page=int(config['page'])-1
    out={}
    for tag,path in [('before',before_pdf),('after',after_pdf)]:
        with fitz.open(path) as doc:
            pix=doc[page].get_pixmap(matrix=fitz.Matrix(1.8,1.8),clip=rect,alpha=False)
            out[tag]='data:image/png;base64,'+base64.b64encode(pix.tobytes('png')).decode('ascii')
    return out


def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strict', action='store_true', help='Return 1 for a generated but blocked report')
    sub=parser.add_subparsers(dest='command',required=True)
    fixture=sub.add_parser('fixture',help='Invented data only; no PDF or external dependency')
    fixture.add_argument('manifest')
    fixture.add_argument('--out',required=True)
    pdf=sub.add_parser('pdf-pair',help='Local PDF images; requires PyMuPDF and private output location')
    for name in ('before','after','review-json'):
        pdf.add_argument('--'+name,required=True)
    pdf.add_argument('--out',required=True)
    args=parser.parse_args(argv)
    try:
        inputs = [args.manifest] if args.command == 'fixture' else [args.before, args.after, args.review_json]
        dest = Path(args.out)
        if any(dest.resolve() == Path(src).resolve() or
               (dest.exists() and dest.samefile(src)) for src in inputs):
            raise ValueError('Report output would overwrite an input')
        if args.command=='fixture':
            cfg=json.loads(Path(args.manifest).read_text(encoding='utf-8'))
            results=review_fixture(cfg)
            images={}
        else:
            cfg=json.loads(Path(args.review_json).read_text(encoding='utf-8'))
            results=audit_pdf_pair(args.before,args.after,cfg)
            # Even failed document preservation produces an honest report; images are local.
            if 'before' not in results or 'after' not in results:
                raise ValueError('PDF audit did not produce comparable geometry')
            images=_render_pdf_crops(args.before,args.after,cfg)
        report=build_report(cfg,results,images)
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(report,encoding='utf-8')
        status = audit_outcome(results)
        print(json.dumps({'report':str(dest),'status':status,
                          'note':'human review and physical scale still required'}))
        return 1 if args.strict and status == 'BLOCKED' else 0
    except (ValueError,OSError,KeyError,ImportError,TypeError,json.JSONDecodeError) as exc:
        print(json.dumps({'status':'ERROR','error':str(exc)}),file=sys.stderr)
        return 2


if __name__=='__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Stronghold visual measurement and preservation gates.

Public-facing fixtures contain invented coordinates only. For a real PDF,
keep source files and private review anchors outside the public repository.

Core geometry checks use Python stdlib. The optional ``pdf-pair`` command
requires locally installed PyMuPDF (imported only for that command).
Neither check proves a physical object's dimensions or a real ruler's calibration.
"""
import argparse
import hashlib
import json
import math
import pathlib
import sys
from typing import Any


def evaluate_anchors(case: dict[str, Any]) -> dict[str, Any]:
    """Compare photo object endpoints with reviewer-verified ruler ticks."""
    required = (
        "ruler_zero_px", "ruler_one_px", "object_left_px", "object_right_px",
        "expected_inches", "tolerance_inches",
    )
    for key in required:
        if key not in case:
            raise ValueError(f"missing required geometry field: {key}")
    x0, x1, left, right, expected, tolerance = (float(case[k]) for k in required)
    if not all(math.isfinite(value) for value in (x0, x1, left, right, expected, tolerance)):
        raise ValueError("ruler and measurement values must be finite")
    if x1 <= x0:
        raise ValueError("ruler one-inch tick must be right of zero-inch tick")
    if right <= left:
        raise ValueError("object right endpoint must be right of left endpoint")
    if expected <= 0 or tolerance < 0:
        raise ValueError("expected must be positive; tolerance must be nonnegative")
    pixels_per_inch = x1 - x0
    measured = (right - left) / pixels_per_inch
    zero_offset = (left - x0) / pixels_per_inch
    reasons: list[str] = []
    if abs(measured - expected) > tolerance:
        reasons.append("measurement_mismatch")
    if abs(zero_offset) > tolerance:
        reasons.append("zero_mark_misalignment")
    verified = case.get("reviewer_verified_ruler_marks") is True
    if not verified:
        reasons.append("ruler_marks_not_visually_verified")
    status = "UNVERIFIED" if not verified else ("FAIL" if reasons else "PASS")
    return {
        "status": status,
        "expected_inches": expected,
        "measured_inches": round(measured, 3),
        "ruler_pixels_per_inch": round(pixels_per_inch, 3),
        "zero_offset_inches": round(zero_offset, 3),
        "tolerance_inches": tolerance,
        "reasons": reasons,
        "limit": "photo/ruler consistency only; physical calibration unverified",
    }


def review_fixture(data: dict[str, Any]) -> dict[str, Any]:
    for field in ("expected_inches", "tolerance_inches"):
        if data["before"][field] != data["after"][field]:
            raise ValueError(f"{field} must match before and after")
    return {
        "case": data.get("case", "synthetic case"),
        "before": evaluate_anchors(data["before"]),
        "after": evaluate_anchors(data["after"]),
    }


def compare_render_bytes_outside_rect(
    before: bytes, after: bytes, width: int, height: int,
    allowed_rect: tuple[int, int, int, int],
) -> int:
    """Count changed RGB pixels outside an explicitly approved image region.

    Rect is [x0,y0,x1,y1) in raster pixels. Reject bad/mismatched buffers.
    """
    if width <= 0 or height <= 0 or len(before) != width*height*3 or len(after) != len(before):
        raise ValueError("render inputs must have equal dimensions with 3 RGB channels")
    x0, y0, x1, y1 = allowed_rect
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError("approved change rectangle outside image")
    bad = 0
    mv_a, mv_b = memoryview(before), memoryview(after)
    for y in range(height):
        row = y*width*3
        spans = [(row, row+width*3)] if y < y0 or y >= y1 else [
            (row, row+x0*3), (row+x1*3, row+width*3)
        ]
        for start, end in spans:
            if mv_a[start:end] == mv_b[start:end]:
                continue
            for i in range(start, end, 3):
                if mv_a[i:i+3] != mv_b[i:i+3]:
                    bad += 1
    return bad


def _green_tube_extent(page: Any, roi_pdf: list[float], scale: int = 2) -> tuple[int, int]:
    """Targeted detector: bounds of green tube in a preselected photo ROI.

    For other objects, use a different detector or manually verified anchors.
    This is NOT an OCR, measurement-reading, or generic image-understanding tool.
    """
    import fitz  # Optional local dependency, deliberately not required by unit tests.
    pix = page.get_pixmap(matrix=fitz.Matrix(scale,scale), alpha=False, colorspace=fitz.csRGB)
    x0,y0,x1,y1 = [int(v*scale) for v in roi_pdf]
    if not (0 <= x0 < x1 <= pix.width and 0 <= y0 < y1 <= pix.height):
        raise ValueError("tube ROI does not fit page")
    cols: list[int] = []
    raw = pix.samples
    row_bytes = pix.width * 3
    for x in range(x0,x1):
        hits = 0
        for y in range(y0,y1):
            pos=y*row_bytes+x*3
            red,green,blue = raw[pos],raw[pos+1],raw[pos+2]
            if (red < 180 and green > 90 and green > 1.13*red and green > 1.10*blue):
                hits += 1
        if hits >= 3:
            cols.append(x)
    if not cols:
        raise ValueError("no green tube was detected in the selected crop")
    # Require a contiguous object, not isolated green dots or captions.
    runs = []
    start = prev = cols[0]
    for x in cols[1:]:
        if x == prev+1:
            prev=x
        else:
            runs.append((start,prev+1))
            start=prev=x
    runs.append((start,prev+1))
    best=max(runs,key=lambda r:r[1]-r[0])
    if best[1]-best[0] < 30:
        raise ValueError("detected region too narrow for a reliable tube measurement")
    return best


def _pdf_preservation(before: Any, after: Any, pnum: int, rect_pdf: list[float], scale:int=2)->dict[str,Any]:
    import fitz
    if len(before) != len(after):
        return {"status":"FAIL", "reason":"page_count_changed", "before_pages":len(before),"after_pages":len(after)}
    changed_pages=[]
    unauthorized=0
    text_pages = []
    outside = {}
    for ix in range(len(before)):
        a,b=before[ix],after[ix]
        if a.get_text() != b.get_text():
            text_pages.append(ix + 1)
        pa=a.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False,colorspace=fitz.csRGB)
        pb=b.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False,colorspace=fitz.csRGB)
        if a.rect != b.rect or pa.width!=pb.width or pa.height!=pb.height:
            return {"status":"FAIL","reason":"page_geometry_changed","page":ix+1}
        if hashlib.sha256(pa.samples).digest()==hashlib.sha256(pb.samples).digest():
            continue
        changed_pages.append(ix+1)
        if ix != pnum-1:
            # Count pixels, not pages. A whole-page edit has no allowed region.
            raw_a, raw_b = pa.samples, pb.samples
            count = sum(raw_a[i:i+3] != raw_b[i:i+3] for i in range(0, len(raw_a), 3))
        else:
            rect = tuple(int(v*scale) for v in rect_pdf)
            count = compare_render_bytes_outside_rect(pa.samples, pb.samples, pa.width, pa.height, rect)
        if count:
            outside[str(ix + 1)] = count
            unauthorized += count
    text_equal = not text_pages
    status="PASS" if unauthorized==0 and text_equal and changed_pages==[pnum] else "FAIL"
    return {"status":status,"total_pages":len(before),"changed_pages":changed_pages,
            "text_changed_pages":text_pages, "outside_pixels_by_page":outside,
            "unchanged_pages":len(before)-len(changed_pages),
            "unauthorized_pixel_changes":unauthorized,"all_extracted_text_unchanged":text_equal,
            "allowed_change_page":pnum,"allowed_change_rect_pdf":rect_pdf,
            "limit":"rendered page comparison; cannot establish classroom or physical outcome"}


def audit_pdf_pair(before_pdf:str,after_pdf:str,review:dict[str,Any])->dict[str,Any]:
    caption = review.get("required_page_text")
    if (not isinstance(caption, list) or not caption
            or any(not isinstance(item, str) or not item.strip() for item in caption)):
        raise ValueError("required_page_text must contain a list of nonblank phrases")
    import fitz
    with fitz.open(before_pdf) as before,fitz.open(after_pdf) as after:
        pnum=int(review["page"])
        if pnum < 1 or pnum>len(before) or pnum>len(after):
            raise ValueError("target page missing")
        preservation=_pdf_preservation(before,after,pnum,review["allowed_change_rect_pdf"])
        outputs={}
        for tag,doc in (("before",before),("after",after)):
            left,right=_green_tube_extent(doc[pnum-1],review["tube_roi_pdf"],2)
            m={
                "ruler_zero_px":review[tag]["ruler_zero_px"],
                "ruler_one_px":review[tag]["ruler_one_px"],
                "object_left_px":left,"object_right_px":right,
                "expected_inches":review["expected_inches"],
                "tolerance_inches":review["tolerance_inches"],
                "reviewer_verified_ruler_marks":review[tag].get("reviewer_verified_ruler_marks",False),
            }
            outputs[tag]=evaluate_anchors(m)
            outputs[tag]["detected_object_endpoints_px"]=[left,right]
        page_text = after[pnum-1].get_text()
        missing = [phrase for phrase in caption if phrase not in page_text]
        outputs["page_text_contract"]={
            "missing_phrases":missing,
            "status":"PASS" if not missing else "FAIL",
            "required_phrases":caption,
        }
        outputs["preservation"]=preservation
        outputs["overall"]="PASS" if (outputs["before"]["status"]=="FAIL" and
              outputs["after"]["status"]=="PASS" and preservation["status"]=="PASS" and
              outputs["page_text_contract"]["status"]=="PASS") else "FAIL"
        outputs["review_scope"]="photo label consistency and document preservation, not physical build"
        return outputs


def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest="command",required=True)
    example=commands.add_parser("fixture",help="Test wholly invented anchor coordinates, no PDF dependency")
    example.add_argument("manifest")
    pdf=commands.add_parser("pdf-pair",help="Optional local PDF audit (requires PyMuPDF)")
    pdf.add_argument("--before",required=True)
    pdf.add_argument("--after",required=True)
    pdf.add_argument("--review-json",required=True)
    args=parser.parse_args(argv)
    try:
        data=json.loads(pathlib.Path(args.manifest if args.command=="fixture" else args.review_json).read_text())
        result=review_fixture(data) if args.command=="fixture" else audit_pdf_pair(args.before,args.after,data)
    except (ValueError,FileNotFoundError,ImportError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"ERROR","reason":str(exc)}),file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    if args.command=="fixture":
        return 0 if result["before"]["status"]=="FAIL" and result["after"]["status"]=="PASS" else 1
    return 0 if result["overall"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())

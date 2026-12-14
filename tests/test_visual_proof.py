"""Visual Proof report: public synthetic fixtures only."""
import pathlib
import io
import json
import tempfile
from contextlib import redirect_stdout
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

from visual_proof import build_report, render_schematic, report_outcome, main
from visual_accuracy import evaluate_anchors


GOOD = {
    'case': 'Invented paper tube',
    'before': {'ruler_zero_px': 100, 'ruler_one_px': 180,
               'object_left_px': 100, 'object_right_px': 340,
               'expected_inches': 4, 'tolerance_inches': .2,
               'reviewer_verified_ruler_marks': True},
    'after': {'ruler_zero_px': 100, 'ruler_one_px': 160,
              'object_left_px': 100, 'object_right_px': 340,
              'expected_inches': 4, 'tolerance_inches': .2,
              'reviewer_verified_ruler_marks': True}
}


class ProofTests(unittest.TestCase):
    def test_bad_before_and_correct_after_are_review_ready_only(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        self.assertEqual(report_outcome(b,a,{'status':'PASS'}),'READY FOR HUMAN REVIEW')
        html=build_report(GOOD,{'before':b,'after':a,'preservation':{'status':'PASS'}})
        self.assertIn('3.000 in',html)
        self.assertIn('4.000 in',html)
        self.assertIn('Physical measurement NOT verified',html)

    def test_missing_ruler_verification_blocks_review_ready(self):
        a=evaluate_anchors({**GOOD['after'],'reviewer_verified_ruler_marks':False})
        b=evaluate_anchors(GOOD['before'])
        self.assertEqual(report_outcome(b,a,{'status':'PASS'}),'BLOCKED')

    def test_missing_page_text_contract_blocks_release(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        results={'before':b,'after':a,'preservation':{'status':'PASS'},
                 'page_text_contract':{'status':'FAIL'},'overall':'FAIL'}
        html=build_report(GOOD,results)
        self.assertIn('BLOCKED',html)

    def test_failed_overall_audit_blocks_release(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        results={'before':b,'after':a,'preservation':{'status':'PASS'},
                 'page_text_contract':{'status':'PASS'},'overall':'FAIL'}
        self.assertIn('BLOCKED',build_report(GOOD,results))

    def test_unpreserved_pages_block_review_ready(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        self.assertEqual(report_outcome(b,a,{'status':'FAIL'}),'BLOCKED')

    def test_injection_in_case_is_escaped(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        html=build_report({**GOOD,'case':'<script>alert(1)</script>'},{'before':b,'after':a})
        self.assertNotIn('<script>alert(1)</script>',html)
        self.assertIn('&lt;script&gt;',html)
        self.assertIn("default-src 'none'",html)

    def test_schematic_ruler_ticks_and_object_ends(self):
        svg=render_schematic(GOOD['after'], 'after')
        self.assertIn('<svg ',svg)
        self.assertIn('0 in',svg)
        self.assertIn('4 in',svg)
        self.assertIn('object',svg)
        self.assertNotIn('<script',svg)

    def test_collapsible_evidence_wraps_on_narrow_screens(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        doc=build_report(GOOD,{'before':b,'after':a})
        self.assertIn('pre{white-space:pre-wrap',doc)

    def test_print_proof_defaults_to_us_letter(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        doc=build_report(GOOD,{'before':b,'after':a})
        self.assertIn('@page{size:letter',doc)

    def test_synthetic_not_claim_preserved_pdf(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        html=build_report(GOOD,{'before':b,'after':a})
        self.assertIn('NOT CHECKED',html)
        self.assertIn('BLOCKED',html)

    def test_cli_case_title_cannot_fake_readiness(self):
        # The input is just invented text. Never infer status from arbitrary HTML content.
        with tempfile.TemporaryDirectory() as td:
            source=pathlib.Path(td)/'input.json'
            output=pathlib.Path(td)/'proof.html'
            source.write_text(json.dumps({**GOOD,'case':'READY FOR HUMAN REVIEW'}))
            stdout=io.StringIO()
            with redirect_stdout(stdout):
                code=main(['fixture',str(source),'--out',str(output)])
            self.assertEqual(code,0)
            self.assertEqual(json.loads(stdout.getvalue())['status'],'BLOCKED')

    def test_image_requires_explicit_data_uri(self):
        b=evaluate_anchors(GOOD['before']);a=evaluate_anchors(GOOD['after'])
        with self.assertRaises(ValueError):
            build_report(GOOD,{'before':b,'after':a},images={'before':'https://example.com/x.png'})

if __name__=='__main__': unittest.main()

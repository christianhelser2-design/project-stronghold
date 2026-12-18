"""Synthetic, public-safe specification for the Stronghold visual-measurement gate."""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from visual_accuracy import evaluate_anchors, review_fixture, compare_render_bytes_outside_rect


class MeasurementTests(unittest.TestCase):
    def test_three_inch_picture_fails_four_inch_instruction(self):
        sample = {
            "ruler_zero_px": 100, "ruler_one_px": 180,
            "object_left_px": 104, "object_right_px": 344,
            "expected_inches": 4, "tolerance_inches": 0.2,
            "reviewer_verified_ruler_marks": True,
        }
        result = evaluate_anchors(sample)
        self.assertEqual(result["status"], "FAIL")
        self.assertAlmostEqual(result["measured_inches"], 3, places=5)
        self.assertIn("measurement_mismatch", result["reasons"])

    def test_four_inch_picture_passes_four_inch_instruction(self):
        sample = {
            "ruler_zero_px": 100, "ruler_one_px": 160,
            "object_left_px": 104, "object_right_px": 344,
            "expected_inches": 4, "tolerance_inches": 0.2,
            "reviewer_verified_ruler_marks": True,
        }
        result = evaluate_anchors(sample)
        self.assertEqual(result["status"], "PASS")
        self.assertAlmostEqual(result["measured_inches"], 4, places=5)

    def test_mark_alignment_also_matters(self):
        # Correct length, but drawn beside the ruler from 1 to 5 inches.
        sample = {
            "ruler_zero_px": 100, "ruler_one_px": 160,
            "object_left_px": 160, "object_right_px": 400,
            "expected_inches": 4, "tolerance_inches": 0.2,
            "reviewer_verified_ruler_marks": True,
        }
        result = evaluate_anchors(sample)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("zero_mark_misalignment", result["reasons"])

    def test_requires_human_verification_of_scale_labels(self):
        sample = {
            "ruler_zero_px": 100, "ruler_one_px": 160,
            "object_left_px": 100, "object_right_px": 340,
            "expected_inches": 4, "tolerance_inches": 0.2,
        }
        result = evaluate_anchors(sample)
        self.assertEqual(result["status"], "UNVERIFIED")
        self.assertIn("ruler_marks_not_visually_verified", result["reasons"])

    def test_rejects_broken_ruler_scale(self):
        sample = {
            "ruler_zero_px": 100, "ruler_one_px": 100,
            "object_left_px": 100, "object_right_px": 340,
            "expected_inches": 4, "tolerance_inches": 0.2,
            "reviewer_verified_ruler_marks": True,
        }
        with self.assertRaises(ValueError):
            evaluate_anchors(sample)

    def test_standalone_synthetic_manifest(self):
        p = pathlib.Path(__file__).resolve().parents[1] / "examples" / "visual_accuracy.synthetic.json"
        result = review_fixture(json.loads(p.read_text()))
        self.assertEqual(result["before"]["status"], "FAIL")
        self.assertEqual(result["after"]["status"], "PASS")

    def test_nonfinite_ruler_coordinate_cannot_pass(self):
        sample = {
            "ruler_zero_px": float("nan"), "ruler_one_px": 160,
            "object_left_px": 100, "object_right_px": 340,
            "expected_inches": 4, "tolerance_inches": 0.2,
            "reviewer_verified_ruler_marks": True,
        }
        with self.assertRaises(ValueError):
            evaluate_anchors(sample)

    def test_nonfinite_tolerance_cannot_hide_mismatch(self):
        sample = {
            "ruler_zero_px": 100, "ruler_one_px": 180,
            "object_left_px": 100, "object_right_px": 340,
            "expected_inches": 4, "tolerance_inches": float("nan"),
            "reviewer_verified_ruler_marks": True,
        }
        with self.assertRaises(ValueError):
            evaluate_anchors(sample)

    def test_recorded_sample_output_matches_generated_fixture(self):
        root = pathlib.Path(__file__).resolve().parents[1] / "examples"
        fixture = json.loads((root / "visual_accuracy.synthetic.json").read_text())
        recorded = json.loads((root / "visual_accuracy.sample-output.json").read_text())
        self.assertEqual(review_fixture(fixture), recorded)

    def test_outside_approved_region_detects_changes(self):
        # 4 x 2 RGB pixels; only x=2 of y=0 may change.
        before = bytes([10]*24)
        after = bytearray(before)
        after[(0*4+2)*3] = 20
        self.assertEqual(compare_render_bytes_outside_rect(before,bytes(after),4,2,(2,0,3,1)),0)
        after[(1*4+1)*3] = 30
        self.assertGreater(compare_render_bytes_outside_rect(before,bytes(after),4,2,(2,0,3,1)),0)

if __name__ == '__main__':
    unittest.main()

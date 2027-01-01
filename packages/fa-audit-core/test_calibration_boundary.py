"""Calibration gate boundary tests for fa-audit-core (issue #9).

Runs with plain `python test_calibration_boundary.py` (no pytest dependency).
Covers:
- Palmer FA formula edge cases
- 1..5 quality grade boundaries
- calibration gate at exactly 1.0% vs 1.001%
- full analyze_leaf_image status assignment at the 1.0% boundary
"""

import os
import tempfile

import cv2
import numpy as np

import ecometr_fa_pipeline as p


RESULTS = []


def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print("  %s  %s" % ("ok  " if cond else "FAIL", name))


def _neutral_gemini():
    return p.GeminiAuditResult(
        status="GEMINI_SKIPPED",
        model=p.GEMINI_MODEL_DEFAULT,
        species_match=None,
        occlusion_risk="unknown",
        damage_type="not_evaluated",
        field_advice="",
        confidence=0.0,
    )


def test_palmer_fa():
    print("test_palmer_fa")
    check("symmetric -> 0", abs(p.compute_palmer_fa(42.0, 42.0)) < 1e-9)
    check("asymmetric known value", abs(p.compute_palmer_fa(43.0, 41.0) - (2 * 2 / 84)) < 1e-9)
    check("zero denominator -> 0", p.compute_palmer_fa(0.0, 0.0) == 0.0)


def test_grade_boundaries():
    print("test_grade_boundaries")
    cases = [
        (0.0549, 1), (0.055, 2), (0.0599, 2), (0.060, 3),
        (0.0649, 3), (0.065, 4), (0.0699, 4), (0.070, 5), (0.5, 5),
    ]
    for fa, expected in cases:
        grade, _ = p.grade_environment(fa)
        check("grade(%s) == %d" % (fa, expected), grade == expected)


def test_calibration_gate_boundary():
    print("test_calibration_gate_boundary")
    neutral = _neutral_gemini()
    cases = [(0.0, "accepted"), (0.9999, "accepted"), (1.0, "accepted"),
             (1.001, "needs_review"), (5.0, "needs_review")]
    for cal, expected in cases:
        status, _ = p.evaluate_quality_gate(cal, neutral)
        check("evaluate_quality_gate(%s) == '%s'" % (cal, expected), status == expected)


def test_status_assignment_boundary():
    print("test_status_assignment_boundary")
    orig = p.detect_and_rectify_template
    img = np.zeros((300, 300, 3), np.uint8)
    cv2.rectangle(img, (60, 60), (240, 240), (45, 160, 55), -1)
    path = os.path.join(tempfile.gettempdir(), "ecometr_calib_test.png")
    cv2.imwrite(path, img)
    try:
        for cal, exp_status, exp_record in [
            (1.0, "OK", "accepted"),
            (1.001, "REJECTED_CALIBRATION", "needs_review"),
        ]:
            def stub(image, *a, _c=cal, **k):
                return image.copy(), _c
            p.detect_and_rectify_template = stub
            res = p.analyze_leaf_image(path)
            check("cal=%s -> status='%s'" % (cal, exp_status), res.status == exp_status)
            check("cal=%s -> record='%s'" % (cal, exp_record), res.record_status == exp_record)
    finally:
        p.detect_and_rectify_template = orig
        if os.path.exists(path):
            os.remove(path)


def main():
    test_palmer_fa()
    test_grade_boundaries()
    test_calibration_gate_boundary()
    test_status_assignment_boundary()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    print("\n%d/%d checks passed" % (passed, total))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

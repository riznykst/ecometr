"""Audit gate tests for PR #14 (fix #11/#12) — named tests requested by Muse.

Runs with plain `python test_audit_gate.py` (no pytest, no GEMINI_API_KEY).
- test_template_not_found_rejected
- test_demo_notes_honest
"""

import json
import os
import tempfile
from dataclasses import asdict

import cv2
import numpy as np

import ecometr_fa_pipeline as p

RESULTS = []


def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print("  %s  %s" % ("ok  " if cond else "FAIL", name))


def test_template_not_found_rejected():
    print("test_template_not_found_rejected")
    blank = np.zeros((300, 300, 3), np.uint8)
    _, err = p.detect_and_rectify_template(blank)
    check("detect returns None (strict)", err is None)

    path = os.path.join(tempfile.gettempdir(), "ecometr_blank.png")
    cv2.imwrite(path, blank)
    try:
        res = p.analyze_leaf_image(path)
        check("template_found == False", res.template_found is False)
        check("calibration_error_pct is None", res.calibration_error_pct is None)
        check("record_status == needs_review", res.record_status == "needs_review")
        check("status == REJECTED_CALIBRATION", res.status == "REJECTED_CALIBRATION")
        check("notes contains TEMPLATE_NOT_FOUND", "TEMPLATE_NOT_FOUND" in res.notes)
        j = json.dumps(asdict(res), ensure_ascii=False)
        check("json has no Infinity", "Infinity" not in j)
        check("json calibration_error_pct is null", '"calibration_error_pct": null' in j)
    finally:
        os.remove(path)


def test_demo_notes_honest():
    print("test_demo_notes_honest")
    os.environ.pop("GEMINI_API_KEY", None)
    os.environ.pop("GOOGLE_API_KEY", None)
    res = p.run_synthetic_demo()
    check("demo gate skipped", res.gemini_audit.status == "GEMINI_SKIPPED")
    check("demo notes do not claim semantic check", "метрологическую и семантическую" not in res.notes)
    check("demo notes honest (не проводилась)", "не проводилась" in res.notes)
    check("demo fa_integral > 0", res.fa_integral > 0)


def main():
    test_template_not_found_rejected()
    test_demo_notes_honest()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    print("\n%d/%d checks passed" % (passed, total))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Gemini gate fallback + schema tests for fa-audit-core (issue #8).

Runs with plain `python test_gemini_gate.py` (no pytest, no GEMINI_API_KEY).
Covers the parts of #8 that do NOT require a real Gemini call:
- GEMINI_RESPONSE_SCHEMA structure
- GEMINI_SKIPPED path (no key)
- GEMINI_ERROR path (SDK/import failure) — numeric metrology untouched
The real structured-output round-trip still needs GEMINI_API_KEY + google-genai.
"""

import os

import numpy as np

import ecometr_fa_pipeline as p

RESULTS = []


def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print("  %s  %s" % ("ok  " if cond else "FAIL", name))


def _img():
    return np.zeros((16, 16, 3), np.uint8)


def test_schema():
    print("test_schema")
    schema = p.GEMINI_RESPONSE_SCHEMA
    props = set(schema.get("properties", {}).keys())
    req = set(schema.get("required", []))
    check("schema type == OBJECT", schema.get("type") == "OBJECT")
    check("5 properties", props == {"species_match", "occlusion_risk", "damage_type", "field_advice", "confidence"})
    check("5 required", req == {"species_match", "occlusion_risk", "damage_type", "field_advice", "confidence"})


def test_skipped():
    print("test_skipped")
    os.environ.pop("GEMINI_API_KEY", None)
    os.environ.pop("GOOGLE_API_KEY", None)
    res = p.audit_leaf_with_gemini(_img(), {})
    check("status == GEMINI_SKIPPED", res.status == "GEMINI_SKIPPED")
    check("species_match is None", res.species_match is None)
    check("occlusion_risk == unknown", res.occlusion_risk == "unknown")
    check("damage_type == not_evaluated", res.damage_type == "not_evaluated")
    check("confidence == 0.0", res.confidence == 0.0)


def test_error_fallback():
    print("test_error_fallback")
    os.environ["GEMINI_API_KEY"] = "fake-key-for-test"
    try:
        res = p.audit_leaf_with_gemini(_img(), {})
        check("status == GEMINI_ERROR", res.status == "GEMINI_ERROR")
        check("damage_type == error", res.damage_type == "error")
        check("confidence == 0.0", res.confidence == 0.0)
    finally:
        os.environ.pop("GEMINI_API_KEY", None)


def test_metrology_isolated():
    print("test_metrology_isolated")
    os.environ.pop("GEMINI_API_KEY", None)
    os.environ.pop("GOOGLE_API_KEY", None)
    res = p.run_synthetic_demo()
    check("fa_integral computed (>0)", res.fa_integral > 0)
    check("5 features present", len(res.features) == 5)
    check("quality_grade in 1..5", 1 <= res.quality_grade <= 5)
    check("gate skipped, metrology unaffected", res.gemini_audit.status == "GEMINI_SKIPPED")


def main():
    test_schema()
    test_skipped()
    test_error_fallback()
    test_metrology_isolated()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    print("\n%d/%d checks passed" % (passed, total))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

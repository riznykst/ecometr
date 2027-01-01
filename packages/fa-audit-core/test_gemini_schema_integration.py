"""Integration tests: schema-invalid -> needs_review (issue #8)."""

import ecometr_fa_pipeline as p
import gemini_schema as gs

RESULTS = []


def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print("  %s  %s" % ("ok  " if cond else "FAIL", name))


def _audit(**kw):
    base = dict(status="OK", model=p.GEMINI_MODEL_DEFAULT, species_match=True,
                occlusion_risk="low", damage_type="none", field_advice="", confidence=0.9)
    base.update(kw)
    return p.GeminiAuditResult(**base)


def test_schema_invalid_routes_to_review():
    print("test_schema_invalid_routes_to_review")
    st, notes = p.evaluate_quality_gate(0.0, _audit(schema_valid=False, schema_validation_mode="jsonschema"))
    check("schema-invalid -> needs_review", st == "needs_review")
    check("notes mention schema validation", "валидацию схемы" in notes)


def test_schema_valid_accepted():
    print("test_schema_valid_accepted")
    st, _ = p.evaluate_quality_gate(0.0, _audit(schema_valid=True, schema_validation_mode="jsonschema"))
    check("schema-valid -> accepted", st == "accepted")


def test_fallback_mode_reported():
    print("test_fallback_mode_reported")
    check("jsonschema_available() is bool", isinstance(gs.jsonschema_available(), bool))


def main():
    test_schema_invalid_routes_to_review()
    test_schema_valid_accepted()
    test_fallback_mode_reported()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    print("\n%d/%d checks passed" % (passed, total))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

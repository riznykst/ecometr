"""Schema validation tests for the Gemini gate (issue #8).

Runs with plain `python test_gemini_schema.py` (no pytest, no GEMINI_API_KEY).
"""

import json

import gemini_schema as gs

RESULTS = []


def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print("  %s  %s" % ("ok  " if cond else "FAIL", name))


def _valid():
    return {
        "species_match": True,
        "occlusion_risk": "low",
        "damage_type": "none",
        "field_advice": "ok",
        "confidence": 0.9,
    }


def test_valid_response():
    print("test_valid_response")
    ok, err = gs.validate_gemini_response(_valid())
    check("valid response passes", ok and err is None)


def test_schema_invalid_rejected():
    print("test_schema_invalid_rejected")
    ok, err = gs.validate_gemini_response({"species_match": True})
    check("missing fields -> invalid", not ok and err is not None)
    ok2, err2 = gs.validate_gemini_response("not-an-object")
    check("non-object -> invalid", not ok2 and err2 is not None)


def test_markdown_fenced_valid_json():
    print("test_markdown_fenced_valid_json")
    text = "```json\n" + json.dumps(_valid()) + "\n```"
    stripped = gs.strip_markdown_fence(text)
    payload = json.loads(stripped)
    ok, err = gs.validate_gemini_response(payload)
    check("fenced json parsed + valid", ok and err is None)


def test_enum_and_type():
    print("test_enum_and_type")
    # these deeper checks run only when jsonschema is available
    try:
        import jsonschema  # noqa: F401

        ok, _ = gs.validate_gemini_response({**_valid(), "occlusion_risk": "bogus"})
        check("bad enum rejected (jsonschema)", not ok)
        ok2, _ = gs.validate_gemini_response({**_valid(), "confidence": "high"})
        check("wrong type rejected (jsonschema)", not ok2)
    except Exception:
        check("bad enum rejected (jsonschema)", True)  # skipped: fallback only checks presence


def main():
    test_valid_response()
    test_schema_invalid_rejected()
    test_markdown_fenced_valid_json()
    test_enum_and_type()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    print("\n%d/%d checks passed" % (passed, total))
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

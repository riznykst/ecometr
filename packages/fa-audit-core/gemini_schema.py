"""JSON Schema validation for the Gemini quality-gate response (issue #8).

Additive module: the numeric metrology (Palmer formula, areas, 5 traits, 1-5
score) is never touched here. Uses the `jsonschema` library when available and
falls back to a minimal required-field check otherwise.
"""

from typing import Any, Optional, Tuple

# Standard JSON Schema (draft-07) for the Gemini structured response.
# Distinct from GEMINI_RESPONSE_SCHEMA (the Gemini API structured-output spec).
GEMINI_RESPONSE_JSON_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": [
        "species_match",
        "occlusion_risk",
        "damage_type",
        "field_advice",
        "confidence",
    ],
    "properties": {
        "species_match": {"type": "boolean"},
        "occlusion_risk": {"type": "string", "enum": ["low", "medium", "high"]},
        "damage_type": {"type": "string"},
        "field_advice": {"type": "string"},
        "confidence": {"type": "number"},
    },
}


def strip_markdown_fence(text: str) -> str:
    """Strip a Markdown code fence (```json ... ```) around a JSON payload."""
    t = text.strip()
    if t.startswith("```"):
        lines = t.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        return "\n".join(lines).strip()
    return t


def jsonschema_available() -> bool:
    """Whether the `jsonschema` library is importable (full validation)."""
    try:
        import jsonschema  # noqa: F401

        return True
    except Exception:
        return False


def validate_gemini_response(payload: Any) -> Tuple[bool, Optional[str]]:
    """Validate a parsed Gemini response against GEMINI_RESPONSE_JSON_SCHEMA.

    Returns (is_valid, error_message). Uses `jsonschema` when installed;
    otherwise falls back to a minimal required-field check.
    """
    try:
        import jsonschema  # noqa: WPS433 (optional dependency)

        try:
            jsonschema.validate(instance=payload, schema=GEMINI_RESPONSE_JSON_SCHEMA)
            return True, None
        except jsonschema.ValidationError as exc:  # noqa: B904
            return False, str(exc)
    except Exception:
        if not isinstance(payload, dict):
            return False, "response is not an object"
        for field in GEMINI_RESPONSE_JSON_SCHEMA["required"]:
            if field not in payload:
                return False, "missing required field: " + field
        return True, None

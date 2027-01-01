#!/usr/bin/env python3
"""
EcoMetr — fa-audit-core
=====================================================================
Fluctuating asymmetry (FA) audit pipeline for biomonitoring of
Acer platanoides (Norway maple).

Two layers with HARD isolation of metrology:

  Layer 1 (metrology)   deterministic, pure-Python numeric computation.
                        The LLM has NO write access to these values.
  Layer 2 (gemini-gate) optional qualitative audit via Gemini
                        (gemini-2.5-flash). Reads a snapshot, never
                        overwrites Layer 1 output.

Palmer formula (Richard Palmer):
    FA_i = 2 * |R_i - L_i| / (R_i + L_i)
    where R_i = right measurement, L_i = left measurement of trait i.

Reference data (GDrive archive, 2011-2013, Kyiv, 8 sample points):
    mean FA ~= 0.0484, SD ~= 0.0184, observed range ~ 0.0168 .. 0.1039.

Calibration gate:
    calibration error must be <= CALIBRATION_MAX_ERROR_PCT (1.0%).
    Exceeding it routes the sample to `needs_review` with reason
    REJECTED_CALIBRATION.

Safe fallback:
    missing GEMINI_API_KEY / GOOGLE_API_KEY or an SDK failure yields
    GEMINI_SKIPPED / GEMINI_ERROR and never aborts the numeric result.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Constants — metrology domain (must NOT be altered by the LLM)
# ---------------------------------------------------------------------------

# The 5 paired traits (standard Zakharov-style set for a maple leaf).
# Units: 1-4 are millimeters, 5 is degrees.
TRAIT_NAMES: List[str] = [
    "half_leaf_width_mm",       # 1. width of the left/right half of the leaf blade
    "second_order_vein_len_mm", # 2. length of the 2nd-order vein (1st from base)
    "vein_base_distance_mm",    # 3. distance between bases of 1st & 2nd 2nd-order veins
    "vein_tip_distance_mm",     # 4. distance between tips of 1st & 2nd 2nd-order veins
    "main_vein_angle_deg",      # 5. angle between the main vein and the 2nd 2nd-order vein
]

CALIBRATION_MAX_ERROR_PCT: float = 1.0

GEMINI_MODEL: str = "gemini-2.5-flash"

# Expected structured output of the Gemini quality gate. The LLM may only
# produce qualitative commentary; it must not recompute or override metrology.
GEMINI_RESPONSE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "risk_flags": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Qualitative risk observations (max 5).",
        },
        "interpretation": {
            "type": "string",
            "description": "One-paragraph ecological interpretation.",
        },
        "confidence": {
            "type": "string",
            "enum": ["low", "medium", "high"],
        },
        "recommendations": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Suggested follow-up actions (max 3).",
        },
    },
    "required": ["risk_flags", "interpretation", "confidence"],
}

# 1..5 integral quality banding (1 = lowest FA / best developmental stability).
# Bands derived from the 2011-2013 Kyiv distribution in the GDrive archive.
FA_BANDS: List[tuple] = [
    (0.000, 0.020, 1),
    (0.020, 0.040, 2),
    (0.040, 0.060, 3),
    (0.060, 0.080, 4),
    (0.080, float("inf"), 5),
]

SCORE_LABELS: Dict[int, str] = {
    1: "very low asymmetry (excellent)",
    2: "low asymmetry (good)",
    3: "moderate asymmetry (acceptable)",
    4: "elevated asymmetry (warning)",
    5: "high asymmetry (critical)",
}


# ---------------------------------------------------------------------------
# Layer 1 — metrology (pure, deterministic)
# ---------------------------------------------------------------------------

def palmer_fa(right: float, left: float) -> float:
    """Palmer FA for one paired trait: FA = 2*|R-L| / (R+L)."""
    denom = right + left
    if denom <= 0:
        raise ValueError("right + left must be positive")
    return 2.0 * abs(right - left) / denom


def integral_fa(per_trait_fa: List[float]) -> float:
    """Per-leaf FA = arithmetic mean of the per-trait FA values."""
    if not per_trait_fa:
        return 0.0
    return sum(per_trait_fa) / len(per_trait_fa)


def score_1_to_5(fa: float) -> int:
    """Map an integral FA value to the 1..5 quality scale."""
    for lo, hi, score in FA_BANDS:
        if lo <= fa < hi:
            return score
    return 5


def calibration_error_pct(measured: float, reference: float) -> float:
    """Relative calibration error in percent."""
    if reference <= 0:
        raise ValueError("reference must be positive")
    return abs(measured - reference) / reference * 100.0


def compute_metrology(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Layer 1: compute every numeric value from the raw measurements.

    This function is intentionally free of any LLM dependency. It returns a
    plain dict that is treated as immutable by the rest of the pipeline.
    """
    leaves_out: List[Dict[str, Any]] = []
    per_leaf_fa: List[float] = []

    for leaf in payload.get("leaves", []):
        traits = leaf.get("traits", [])
        per_trait: Dict[str, float] = {}
        per_trait_fa: List[float] = []
        for t in traits:
            name = t.get("name")
            right = float(t["right"])
            left = float(t["left"])
            fa = palmer_fa(right, left)
            per_trait[name] = fa
            per_trait_fa.append(fa)
        leaf_fa = integral_fa(per_trait_fa)
        per_leaf_fa.append(leaf_fa)
        leaves_out.append(
            {
                "leaf_id": leaf.get("leaf_id"),
                "per_trait_fa": per_trait,
                "leaf_fa": leaf_fa,
                "score_1_5": score_1_to_5(leaf_fa),
            }
        )

    sample_fa = integral_fa(per_leaf_fa)
    sample_score = score_1_to_5(sample_fa)

    # Calibration gate
    calib = payload.get("calibration")
    calibration: Dict[str, Any] = {"status": "ok", "error_pct": None, "reason": None}
    routing = "accepted"
    if calib:
        measured = float(calib["measured_mm"])
        reference = float(calib["reference_mm"])
        err = calibration_error_pct(measured, reference)
        calibration["error_pct"] = round(err, 4)
        if err > CALIBRATION_MAX_ERROR_PCT:
            calibration["status"] = "rejected"
            calibration["reason"] = "REJECTED_CALIBRATION"
            routing = "needs_review"

    return {
        "sample_id": payload.get("sample_id"),
        "location": payload.get("location"),
        "layer": "metrology",
        "palmer_fa": {
            "per_leaf": leaves_out,
            "sample_fa": sample_fa,
            "n_leaves": len(leaves_out),
            "n_traits": len(TRAIT_NAMES),
        },
        "integral_score_1_5": sample_score,
        "quality_grade": SCORE_LABELS[sample_score],
        "calibration": calibration,
        "routing": routing,
    }


# ---------------------------------------------------------------------------
# Layer 2 — Gemini quality gate (optional, read-only over metrology)
# ---------------------------------------------------------------------------

def _build_gemini_client():
    """Best-effort construction of a Gemini client (google-genai or legacy)."""
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        return None, None
    try:
        from google import genai  # google-genai SDK
        return genai.Client(api_key=key), "genai"
    except Exception:
        pass
    try:
        import google.generativeai as genai_legacy  # legacy SDK
        genai_legacy.configure(api_key=key)
        return genai_legacy, "generativeai"
    except Exception:
        return None, None


def _render_prompt(snapshot: Dict[str, Any]) -> str:
    """Render the read-only metrology snapshot into a qualitative-only prompt."""
    return (
        "You are an ecological audit assistant for the EcoMetr biomonitoring "
        "project (fluctuating asymmetry of Acer platanoides leaves).\n"
        "The numeric metrology below is FINAL and authoritative — do NOT "
        "recompute, correct, or invent any numbers. Provide only qualitative "
        "commentary: risk flags, interpretation, and recommendations.\n\n"
        "Metrology snapshot (read-only):\n"
        + json.dumps(snapshot, ensure_ascii=False, indent=2)
    )


def run_gemini_gate(
    payload: Dict[str, Any], metrology: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Layer 2: qualitative audit. Returns a status + audit blob. On any failure
    it degrades to GEMINI_SKIPPED / GEMINI_ERROR and never touches metrology.
    """
    client, backend = _build_gemini_client()
    if client is None:
        return {"status": "GEMINI_SKIPPED", "audit": None, "error": None}

    # Read-only snapshot — the LLM sees a copy, not a live reference.
    snapshot = json.loads(json.dumps(metrology))

    try:
        if backend == "genai":
            resp = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=_render_prompt(snapshot),
                config={
                    "response_mime_type": "application/json",
                    "response_json_schema": GEMINI_RESPONSE_SCHEMA,
                },
            )
            audit = json.loads(resp.text)
        else:  # legacy generativeai
            import google.generativeai as g

            resp = g.GenerativeModel(GEMINI_MODEL).generate_content(
                _render_prompt(snapshot)
            )
            audit = {"raw": resp.text}
        return {"status": "GEMINI_OK", "audit": audit, "error": None}
    except Exception as exc:  # noqa: BLE001 — must never crash the pipeline
        return {
            "status": "GEMINI_ERROR",
            "audit": None,
            "error": f"{type(exc).__name__}: {exc}",
        }


def audit_leaf(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Full pipeline: Layer 1 (metrology) -> Layer 2 (gemini gate)."""
    metrology = compute_metrology(payload)
    result: Dict[str, Any] = dict(metrology)  # Layer 1 values are authoritative
    result["gemini_gate"] = run_gemini_gate(payload, metrology)
    # Hard invariant: the LLM gate must never alter the numeric metrology keys.
    assert result["integral_score_1_5"] == metrology["integral_score_1_5"]
    assert result["palmer_fa"]["sample_fa"] == metrology["palmer_fa"]["sample_fa"]
    return result


# ---------------------------------------------------------------------------
# Demo data & image-mode stub
# ---------------------------------------------------------------------------

def demo_payload() -> Dict[str, Any]:
    """A synthetic but realistic sample grounded in the 2011-2013 GDrive data."""
    import random

    rnd = random.Random(42)  # deterministic demo
    ranges = [(35.0, 55.0), (34.0, 55.0), (70.0, 106.0), (40.0, 115.0), (54.0, 140.0)]
    leaves = []
    for i in range(10):
        traits = []
        for j, name in enumerate(TRAIT_NAMES):
            base = rnd.uniform(*ranges[j])
            traits.append(
                {
                    "name": name,
                    "right": round(base, 1),
                    "left": round(base + rnd.uniform(-1.5, 1.5), 1),
                }
            )
        leaves.append({"leaf_id": f"demo-{i + 1:02d}", "traits": traits})
    return {
        "sample_id": "demo-sample",
        "location": "synthetic",
        "leaves": leaves,
        "calibration": {"measured_mm": 10.02, "reference_mm": 10.00},
    }


def image_mode_payload(image_path: str) -> Dict[str, Any]:
    """
    `--image` mode: extract the 5 paired measurements from a leaf photo.

    NOTE: automated extraction (landmark detection of the 5 traits from an
    image) is a computer-vision step that is out of scope for this
    reconstruction. Until it is implemented, --image returns a routed
    `needs_review` result with an explicit note instead of fabricating numbers.
    """
    return {
        "sample_id": os.path.basename(image_path),
        "location": "image-input",
        "image_path": image_path,
        "leaves": [],
        "_image_extraction": "PENDING: landmark detection for the 5 paired traits",
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="ecometr_fa_pipeline",
        description="EcoMetr fluctuating-asymmetry audit pipeline "
        "(metrology + two-layer Gemini gate).",
    )
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="run the synthetic demo sample")
    mode.add_argument("--image", metavar="PATH", help="run on a leaf image (CV step pending)")
    p.add_argument("--input", metavar="JSON", help="path to a JSON measurement payload")
    p.add_argument("--no-gemini", action="store_true", help="skip the Gemini gate")
    return p.parse_args(argv)


def _emit(obj: Dict[str, Any]) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv: Optional[List[str]] = None) -> int:
    args = _parse_args(argv)
    if args.demo:
        payload = demo_payload()
    elif args.image:
        payload = image_mode_payload(args.image)
    elif args.input:
        with open(args.input, "r", encoding="utf-8") as fh:
            payload = json.load(fh)
    else:
        _parse_args(["--help"])
        return 0

    if payload.get("_image_extraction"):
        # Image mode is not implemented yet — do not fabricate measurements.
        _emit(
            {
                "sample_id": payload["sample_id"],
                "routing": "needs_review",
                "reason": "IMAGE_EXTRACTION_PENDING",
                "note": payload["_image_extraction"],
                "gemini_gate": {"status": "GEMINI_SKIPPED", "audit": None, "error": None},
            }
        )
        return 0

    if args.no_gemini:
        _emit(compute_metrology(payload))
        return 0

    _emit(audit_leaf(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# `fa-audit-core`

Target technical module of **EcoMetr** (`ecometr.com`): the fluctuating
asymmetry (FA) audit core for biomonitoring of **Acer platanoides**.

## Role

Computes the Palmer FA index from 5 paired leaf traits, maps it to an integral
1–5 quality score, enforces a calibration gate, and (optionally) runs a
two-layer **Gemini** quality gate. Metrology is **hard-isolated** from the LLM:
Gemini may only add qualitative commentary and can never overwrite or invent
the numbers.

## Layers

| Layer | Name | Responsibility | LLM access |
|-------|------|----------------|------------|
| 1 | `metrology` | Palmer FA, 5 traits, 1–5 score, calibration | none (pure Python) |
| 2 | `gemini-gate` | qualitative audit via `gemini-2.5-flash` | read-only snapshot |

## Formula

Palmer formula (per trait):

```
FA_i = 2 * |R_i - L_i| / (R_i + L_i)
```

- `R_i` — right-side measurement, `L_i` — left-side measurement.
- Per-leaf FA = arithmetic mean of the 5 per-trait FA values.
- Sample FA = mean over leaves.
- Integral score `1..5`: `1` = lowest FA (best stability) … `5` = highest FA.

Bands (from the 2011–2013 Kyiv reference distribution, mean ≈ 0.0484):

| FA range | Score |
|----------|-------|
| 0.000–0.020 | 1 |
| 0.020–0.040 | 2 |
| 0.040–0.060 | 3 |
| 0.060–0.080 | 4 |
| ≥ 0.080 | 5 |

## The 5 paired traits

1. `half_leaf_width_mm` — width of the left/right half of the leaf blade
2. `second_order_vein_len_mm` — length of the 2nd-order vein
3. `vein_base_distance_mm` — distance between bases of 1st & 2nd 2nd-order veins
4. `vein_tip_distance_mm` — distance between tips of 1st & 2nd 2nd-order veins
5. `main_vein_angle_deg` — angle between the main vein and the 2nd 2nd-order vein

## Input JSON

```json
{
  "sample_id": "sample-001",
  "location": "Syretskyi Hai park",
  "leaves": [
    {
      "leaf_id": "L01",
      "traits": [
        {"name": "half_leaf_width_mm", "right": 42.0, "left": 43.0},
        {"name": "second_order_vein_len_mm", "right": 44.0, "left": 41.0},
        {"name": "vein_base_distance_mm", "right": 86.0, "left": 84.0},
        {"name": "vein_tip_distance_mm", "right": 94.4, "left": 97.2},
        {"name": "main_vein_angle_deg", "right": 113.4, "left": 113.2}
      ]
    }
  ],
  "calibration": {"measured_mm": 10.02, "reference_mm": 10.00}
}
```

## Output JSON (excerpt)

```json
{
  "sample_id": "sample-001",
  "layer": "metrology",
  "palmer_fa": {"sample_fa": 0.0484, "n_leaves": 1, "n_traits": 5},
  "integral_score_1_5": 3,
  "quality_grade": "moderate asymmetry (acceptable)",
  "calibration": {"status": "ok", "error_pct": 0.2, "reason": null},
  "routing": "accepted",
  "gemini_gate": {"status": "GEMINI_OK|GEMINI_SKIPPED|GEMINI_ERROR", "audit": {}, "error": null}
}
```

## Modes

- `--demo` — synthetic sample grounded in the real 2011–2013 dataset.
- `--image PATH` — leaf-photo mode; landmark extraction is **pending** (CV step),
  returns `routing: needs_review`, `reason: IMAGE_EXTRACTION_PENDING` instead of
  fabricating numbers.
- `--input FILE.json` — process an explicit measurement payload.
- `--no-gemini` — metrology only (skip the Gemini gate).

## Invariants (security / correctness)

- **Metrology isolation** — the LLM cannot overwrite the Palmer formula, leaf /
  hole area, the 5 traits, or the integral 1–5 score.
- **Calibration gate** — error must be `<= 1.0%`; otherwise `REJECTED_CALIBRATION`
  and routing to `needs_review`.
- **Safe fallback** — missing `GEMINI_API_KEY` / `GOOGLE_API_KEY` or an SDK
  failure returns `GEMINI_SKIPPED` / `GEMINI_ERROR` and never aborts the numeric
  result.

## Run

```bash
python ecometr_fa_pipeline.py --demo
python ecometr_fa_pipeline.py --input sample.json --no-gemini
```

No third-party dependencies are required for the metrology core; the Gemini
layer is optional and imports `google-genai` (or legacy `google-generativeai`)
only when an API key is present.

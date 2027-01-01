# fa-audit-core

Deterministic fluctuating-asymmetry audit core for EcoMetr (ecometr.com), with an isolated Gemini semantic quality gate.

## Run

```bash
python ecometr_fa_pipeline.py --demo
python ecometr_fa_pipeline.py --image path/to/leaf_on_template.jpg
```

Optional: `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) enables the Gemini gate (`gemini-2.5-flash`). Without a key the result carries `gemini_audit.status = "GEMINI_SKIPPED"`; SDK/API failure yields `"GEMINI_ERROR"`. Numeric metrology is unaffected in both cases.

## Input

- `--image`: photo of an *Acer platanoides* leaf on an A4 calibration template.
- `--demo`: synthetic smoke test, no photo needed.

## Output (JSON)

`status` (`OK` / `REJECTED_CALIBRATION`), `record_status` (`accepted` / `needs_review`), `calibration_error_pct`, `area_mm2`, `hole_area_mm2`, `features` (5 paired measurements with Palmer FA each), `fa_integral`, `quality_grade` (1–5), `quality_label`, `gemini_audit` (`status`, `model`, `species_match`, `occlusion_risk`, `damage_type`, `field_advice`, `confidence`), `notes`.

## Invariants

- LLM output never rewrites the Palmer formula, leaf/hole area, the 5 paired features, or the 1–5 grade.
- Calibration gate: error ≤1.0%; above that `REJECTED_CALIBRATION` + `needs_review`.
- Gemini gate is advisory only: species/occlusion/damage/retake advice.

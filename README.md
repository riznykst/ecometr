# EcoMetr

Biomonitoring of *Acer platanoides* via fluctuating asymmetry (Palmer formula, 1–5 scale) + two-layer Gemini API quality gate. Project site: ecometr.com.

## Architecture

1. **Deterministic metrology** (`packages/fa-audit-core`, layer:metrology): OpenCV homography calibration with a ≤1.0% error gate, leaf segmentation with hole subtraction, 5 paired bilateral features, Palmer FA `2*|P-L|/(P+L)`, Zakharov/Anoshkina 1–5 quality grade.
2. **Gemini quality gate** (layer:gemini-gate): `gemini-2.5-flash` Vision + Structured Output (`GEMINI_RESPONSE_SCHEMA`) for species validation, occlusion/lighting risk, damage classification and retake advice. The LLM never overrides numeric measurements: Palmer formula, leaf/hole area, the 5 paired features and the 1–5 grade are computed only by the deterministic layer.

Calibration error above 1.0% routes the record to `needs_review` with status `REJECTED_CALIBRATION`. Without `GEMINI_API_KEY`/`GOOGLE_API_KEY` or on SDK failure the pipeline returns `GEMINI_SKIPPED`/`GEMINI_ERROR` and still completes the numeric calculation.

## Context

Source of truth #1 is the EcoMetr folder on Google Drive (feature/hackathon plan, demo pitch deck, submission checklist, pipeline). Source of truth #2 is this repository (issues, milestones, PRs). Chat commands are the control layer. Conflicts are recorded in [BACKLOG_SYNC.md](BACKLOG_SYNC.md) and in issues labelled `conflict:backlog-sync`, never overwritten silently.

Hackathon deadline orientation: 10 January 2027, 23:59 PST; afterwards adaptation for Horizon Europe / EU Cascade Funding.

## Module

See [packages/fa-audit-core/README.md](packages/fa-audit-core/README.md).

## Calibration sheet

[A4 calibration sheet (ArUco DICT_4X4_50, print at 100%)](testdata/A4_Calibration_Sheet_ArUco_DICT_4X4_50.pdf)

[Dataset manifest](DATASET_MANIFEST.md)
Live demo: https://ecometr.onrender.com

# EcoMetr — Hackathon Submission Checklist

> ⚠️ **`source:gdrive-pending`** — This file is a **draft scaffold**, not a
> faithful transcription. The authoritative source
> `EcoMetr — Hackathon Submission Checklist` was **not found** in the available
> local Google Drive archive export (2026-09-27). Reconcile against the GDrive
> original before submission.
> Tracked by issue: `conflict:backlog-sync` (see `BACKLOG_SYNC.md`).

## Deadline

**2027-01-10 23:59 PST** (hackathon submission window).

## Draft checklist

- [ ] **Repository** — public at submission time (currently private; flip visibility).
- [ ] **`fa-audit-core`** — pipeline runs `--demo` end-to-end, metrology isolated from LLM.
- [ ] **Calibration gate** — `<= 1.0%` enforced; `REJECTED_CALIBRATION` path verified.
- [ ] **Safe fallback** — `GEMINI_SKIPPED` / `GEMINI_ERROR` verified without an API key.
- [ ] **Demo video** — short walkthrough of the two-layer gate.
- [ ] **Pitch deck** — reconciled from GDrive (`docs/pitch_deck.md`).
- [ ] **README** — overview + architecture + GDrive references.
- [ ] **Issue labels** — `module:fa-audit-core`, `layer:metrology`, `layer:gemini-gate`.
- [ ] **Submission form** — project title, description, links, screenshots.

## Grant follow-up (post-hackathon)

- [ ] Map `fa-audit-core` to **Horizon Europe** / **EU Cascade Funding** criteria.

---

**To reconcile from GDrive:** paste/upload the original checklist here, then
delete this scaffold note and the `source:gdrive-pending` label on the tracking issue.

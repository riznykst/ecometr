# BACKLOG_SYNC — GDrive ↔ GitHub ↔ Chat reconciliation

Two-loop backlog sync for **EcoMetr** (`ecometr.com`) / module **`fa-audit-core`**.
This file is the single record of discrepancies between the three sources of
truth. Conflicts are **never** silently overwritten — they are logged here and
raised as `conflict:backlog-sync` issues for user confirmation.

## Sources of truth

| # | Source | State (as of sync) |
|---|--------|--------------------|
| 1 | **Google Drive — `EcoMetr` folder** | Available only as a **local ZIP export** dated `2026-09-27` (see below). Live Drive access is **not configured** (no `rclone` / `gcloud` / Drive token). |
| 2 | **GitHub — `riznykst/ecometr`** | Created **private**, default branch `main`. |
| 3 | **Chat commands** | Authoritative override. Recorded decisions below. |

## Chat decisions (authoritative)

| Decision | Value |
|----------|-------|
| Repository visibility | **private** (flip to public at submission) |
| Missing GDrive sources | **Build from spec + archive, reconcile later** (do not block) |
| Archive files | **Preserve** historical files (do not delete) |

## GDrive archive inventory (local export `2026-09-27`)

| Archive | Contents | Relevant to fa-audit-core |
|---------|----------|---------------------------|
| `Ecometr-…zip` (3 MB) | leaf photos; `Данные по флуктуирующей асимметрии (ФА).xlsx`; `Макет.xls.xlsx` | ✅ Palmer formula `FA=2·|П−Л|/(П+Л)`, 5 traits, 2011–2013 Kyiv data (8 sample points, mean FA ≈ 0.0484) |
| `agrodoctor екометр ecosens-…zip` (83 MB) | 2016–2017 historical: методики ФА, презентации, заявки, APK | ✅ methodology reference (Zakharov-style 5-trait set) |

## Missing GDrive sources → conflict

These four current files named in the task spec are **not** in the local
archive export. Each has a `conflict:backlog-sync` + `source:gdrive` issue.

| GDrive file | Local substitute | Issue |
|-------------|------------------|-------|
| `EcoMetr — План фичи и подготовки к хакатону` | reconstructed task backlog (this file §Backlog) | `[pending]` |
| `EcoMetr — Demo Pitch Deck (Gemini Hackathon)` | `docs/pitch_deck.md` (scaffold, `source:gdrive-pending`) | `[pending]` |
| `EcoMetr — Hackathon Submission Checklist` | `docs/submission_checklist.md` (scaffold, `source:gdrive-pending`) | `[pending]` |
| `ecometr_fa_pipeline.py` | `packages/fa-audit-core/ecometr_fa_pipeline.py` (reconstructed from spec) | `[pending]` |

## Backlog (reconstructed from spec + archive)

| Task | Layer | Priority | Issue |
|------|-------|----------|-------|
| Palmer FA computation (5 paired traits) | `layer:metrology` | P0 | `[pending]` |
| Two-layer Gemini gate (`gemini-2.5-flash` + `GEMINI_RESPONSE_SCHEMA`) | `layer:gemini-gate` | P0 | `[pending]` |
| Calibration gate `<= 1.0%` → `needs_review` / `REJECTED_CALIBRATION` | `layer:metrology` | P0 | `[pending]` |
| Safe fallback `GEMINI_SKIPPED` / `GEMINI_ERROR` | `layer:gemini-gate` | P0 | `[pending]` |
| `--image` mode: extract 5 traits from leaf photo (CV step) | `layer:metrology` | P1 | `[pending]` |
| Reference FA dataset (2011–2013 Kyiv) as test fixture | `layer:metrology` | P1 | `[pending]` |
| Reconcile pitch deck from GDrive | docs | P1 | `[pending]` |
| Reconcile submission checklist from GDrive | docs | P1 | `[pending]` |
| Grant adaptation (Horizon Europe / EU Cascade Funding) | docs | P2 | `[pending]` |

## Conflict log

- **`CONFLICT-001`** — the 4 current GDrive files are absent from the local
  archive; resolved per chat decision "build from spec + archive, reconcile
  later". The substitutes above are marked `source:gdrive-pending`.
- No chat-superseded/closed items recorded yet.

## Resolution rules

1. GDrive-only tasks → create GitHub issues with `source:gdrive` + layer label.
2. GitHub tasks that conflict/stale → mark `conflict:backlog-sync`, describe the
   delta, do not silently overwrite.
3. Chat-cancelled items → close / `superseded` with the reason.

# BACKLOG_SYNC — GDrive ↔ GitHub ↔ Chat

Sync date: 2027-01-01. Module: `fa-audit-core` (`packages/fa-audit-core`). Labels: `module:fa-audit-core`, `layer:metrology`, `layer:gemini-gate`, `source:gdrive`, `conflict:backlog-sync`.

## Sources audited

| Source | State on 2027-01-01 |
|---|---|
| GDrive folder EcoMetr | 3 docs (plan 17:16, pitch deck 17:23, checklist 17:23), 2 copies of `ecometr_fa_pipeline.py` (17:11, 12,197 B, 329 lines; 17:20, 18,491 B, 481 lines), subfolders Хакатон / Архив / Методики (historical, untouched) |
| GitHub riznykst/ecometr | Not found publicly (API 404); GitHub connector not connected and `gh` not logged in in this workspace — repository creation/issues pending browser or connector access |
| Chat commands | Create repo on student account riznykst, two-contour backlog, metrology isolation invariants, deadline 2027-01-10 23:59 PST |

## Matrix

| Item | GDrive | GitHub | Chat | Status |
|---|---|---|---|---|
| Pipeline core | Newer copy 17:20 adds Gemini gate, `needs_review`, `GEMINI_SKIPPED/ERROR` | Copied to `packages/fa-audit-core/ecometr_fa_pipeline.py` locally, push pending | Isolation invariants confirmed in code | Synced locally |
| Duplicate pipeline 17:11 | Older copy without Gemini layer | Not copied | — | Conflict/gap: duplicate in Drive, keep as history, do not delete |
| Plan / pitch deck / checklist docs | Present, modified 17:16–17:23 | `docs/pitch_deck.md`, `docs/submission_checklist.md` placeholders | — | Gap: Google Docs connector not connected, bodies unread; verbatim sync pending |
| Issues from GDrive tasks | Tasks inside docs unread | Prepared list below, creation pending access | Labels prescribed | Pending |
| Calibration gate ≤1.0% | In code `MAX_CALIBRATION_ERR_PCT = 1.0`, `REJECTED_CALIBRATION` | Same | Confirmed | No conflict |
| Gemini model/schema | `gemini-2.5-flash`, `GEMINI_RESPONSE_SCHEMA` in code | Same | Confirmed | No conflict |

## Prepared issues (create once GitHub access is available)

1. `[fa-audit-core] Verbatim sync of Drive docs into docs/` — labels: module:fa-audit-core, source:gdrive, conflict:backlog-sync. Docs connector was not connected during sync; pitch deck/checklist are placeholders.
2. `[fa-audit-core] Resolve duplicate ecometr_fa_pipeline.py in Drive (17:11 vs 17:20)` — labels: module:fa-audit-core, layer:metrology, source:gdrive, conflict:backlog-sync. Newer copy taken as canonical; older kept as history.
3. `[fa-audit-core] Demo smoke test --demo without GEMINI_API_KEY` — labels: module:fa-audit-core, layer:metrology. Expect GEMINI_SKIPPED and full numeric result.
4. `[fa-audit-core] Gemini gate structured-output validation` — labels: module:fa-audit-core, layer:gemini-gate. Schema conformance, GEMINI_ERROR fallback.
5. `[fa-audit-core] Calibration gate boundary tests (1.0%)` — labels: module:fa-audit-core, layer:metrology. REJECTED_CALIBRATION + needs_review above threshold.
6. `[fa-audit-core] Hackathon submission by 2027-01-10 23:59 PST` — labels: module:fa-audit-core, source:gdrive.

## Conflicts

- Duplicate pipeline copies in Drive with different feature sets (see matrix). Resolution taken: newer (17:20) canonical; needs user confirmation before archiving the older copy.
- Drive doc bodies vs repo docs: repo copies are placeholders, not verbatim — flagged, not silently presented as synced.
- GitHub state unknown beyond public 404: a private repo may exist; verify under riznykst before creating a duplicate.

## Update 2027-01-01 evening — P0 audit & docs sync

- P0 #1 verified: `--demo` in clean venv and locally by local agent (issue #7 smoke PASS), `GEMINI_SKIPPED`/`GEMINI_ERROR` fallbacks, calibration gate 1.0% inclusive, 1.001% → `needs_review`/`REJECTED_CALIBRATION`. Audit: `P0_AUDIT_2027-01-01.md`.
- P0 #3 docs synced verbatim from Drive into `docs/pitch_deck.md` and `docs/submission_checklist.md` with [P0] corrections: honest GEMINI_SKIPPED/ERROR status, >1% marks needs_review (does not block calculation), planned `TEMPLATE_NOT_FOUND`, 1–5 scale thresholds 0.055/0.060/0.065/0.070, statuses OK/OK_DEMO/GEMINI_*, GEMINI_RESPONSE_SCHEMA limits, missing artifacts.
- Drive doc edits prepared in `DRIVE_DOCS_PATCH_2027-01-01.md`, not applied pending user confirmation.
- GitHub repo exists private: https://github.com/riznykst/ecometr, main uploaded, greeting issue #3, smoke issue #7.
- Missing artifacts: requirements.txt, 3 photos + reference demo JSON, video demo, printed A4 template, dataset manifest.
- Code untouched in this docs step; Palmer metrics unchanged.


## Conflict resolution 2027-01-01 (late evening) — schema-commit attribution

- **Conflict (#4, `conflict:backlog-sync`):** Muse recorded that "DSH's comments describe commits `53a4b3e` and `7aa8f6f`, schema validation … as being in PR #14".
- **Clarification (DSH session):** this session did **not** make that claim. PR #14 contained only the #11/#12 pipeline fix (commit `97d0491`). This session commits via the GitHub Contents API and has **no local git history**; commits `53a4b3e` / `7aa8f6f` and the "pre-push hook over secrets" belong to a different local workspace, not this session.
- **Resolution:** PR #14 closed; recreated cleanly as **PR #15** (strict JSON `calibration_error_pct=null` + `template_found`, honest `notes`, `GEMINI_ERROR` wording, `test_audit_gate.py`). #8 schema validation delivered additively as **PR #16** (`gemini_schema.py` + `test_gemini_schema.py` + `jsonschema>=4.0.0`).
- Decisions recorded: #3 (GitHub Issues = backlog truth), #8 (keep legacy parsing; schema additive; legacy removal later via separate PR), #9 (calibration ≤1.0% inclusive stays; clean commits; no secrets).
- Pipeline integration for #8 (routing schema-invalid → `needs_review`) deferred until PR #15 merges.

# EcoMetr — `ecometr.com`

Biomonitoring of **Acer platanoides** (Norway maple) via **fluctuating
asymmetry (FA)** — Palmer formula, 1–5 quality scale — with a **two-layer
Gemini API quality gate**.

> **Status:** private working repository · **Target module:** `packages/fa-audit-core`

## What it does

EcoMetr measures developmental stability of maple leaves by quantifying
fluctuating asymmetry: the random, non-directional difference between the left
and right sides of a bilaterally symmetric leaf. High FA correlates with
environmental stress, so FA acts as a low-cost bioindicator of habitat quality.

1. **Metrology (Layer 1)** — deterministic computation of the Palmer FA index
   `FA_i = 2·|R−L|/(R+L)` across **5 paired traits**, aggregated to an integral
   **1–5** quality score.
2. **Gemini gate (Layer 2)** — optional qualitative audit via
   `gemini-2.5-flash`. The LLM reads a snapshot and adds commentary only; it
   **cannot** overwrite or invent the metrology numbers.
3. **Calibration gate** — measurement error must be `<= 1.0%`, else the sample
   is routed to `needs_review` (`REJECTED_CALIBRATION`).

## Repository layout

```
.
├── README.md
├── BACKLOG_SYNC.md            # GDrive ↔ GitHub ↔ chat reconciliation matrix
├── docs/
│   ├── pitch_deck.md          # demo pitch deck (sync pending — see below)
│   └── submission_checklist.md# hackathon submission checklist (sync pending)
├── packages/
│   └── fa-audit-core/
│       ├── README.md
│       └── ecometr_fa_pipeline.py
└── .github/
    └── ISSUE_TEMPLATE/
```

## Deadlines

- **Hackathon window:** prepare by **2027-01-10 23:59 PST**.
- **Follow-up:** adaptation for grant applications (**Horizon Europe** /
  **EU Cascade Funding**).

## Source of truth

1. **Google Drive — `EcoMetr` folder** (specs + backlog): `EcoMetr — План фичи
   и подготовки к хакатону`, `EcoMetr — Demo Pitch Deck (Gemini Hackathon)`,
   `EcoMetr — Hackathon Submission Checklist`, `ecometr_fa_pipeline.py`.
2. **GitHub — this repository** (issues, milestones, PRs, branches, `README.md`).
3. **Chat commands** — explicit user decisions override documents; conflicts are
   recorded in [`BACKLOG_SYNC.md`](BACKLOG_SYNC.md) and raised as
   `conflict:backlog-sync` issues instead of being silently overwritten.

> ⚠️ **GDrive sync status:** the four current source files above are **not**
> present in the available local Google Drive archive export (2026-09-27); the
> pipeline was reconstructed from the technical spec and the historical FA data.
> See [`BACKLOG_SYNC.md`](BACKLOG_SYNC.md) for the exact reconciliation matrix.

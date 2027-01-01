# EcoMetr — Demo Pitch Deck (Gemini Hackathon)

> ⚠️ **`source:gdrive-pending`** — This file is a **draft scaffold**, not a
> faithful transcription. The authoritative source
> `EcoMetr — Demo Pitch Deck (Gemini Hackathon)` was **not found** in the
> available local Google Drive archive export (2026-09-27). Reconcile this
> document against the GDrive original before submission.
> Tracked by issue: `conflict:backlog-sync` (see `BACKLOG_SYNC.md`).

## 1. Problem

Urban and industrial pollution degrades habitats, but traditional chemical
monitoring is expensive, slow, and point-sampled. A cheap, spatially dense
bioindicator is needed.

## 2. Solution

**EcoMetr** — biomonitoring via **fluctuating asymmetry (FA)** of
*Acer platanoides* leaves. FA is a sensitive, low-cost proxy for environmental
stress; the Palmer formula turns leaf measurements into a reproducible 1–5
quality score.

## 3. How it works

1. **Measure** — 5 paired traits per leaf (left/right), in the field or from a photo.
2. **Compute** — Palmer FA index `FA = 2·|R−L|/(R+L)` → integral 1–5 score.
3. **Audit** — two-layer Gemini quality gate adds qualitative interpretation
   while the metrology stays strictly numeric and isolated from the LLM.
4. **Calibrate** — measurement error `<= 1.0%`, else `needs_review`.

## 4. Why Gemini (hackathon angle)

The two-layer gate demonstrates responsible AI: the LLM **audits and explains**
but never fabricates the science. A clear, auditable separation of
*measurement* (deterministic) and *interpretation* (generative).

## 5. Demo

- `--demo`: synthetic sample grounded in the real 2011–2013 Kyiv dataset.
- `--image`: leaf-photo mode (landmark extraction pending).

## 6. Roadmap

- Hackathon PoC (by 2027-01-10) → grant adaptation (Horizon Europe / EU Cascade Funding).

---

**To reconcile from GDrive:** paste/upload the original deck here, then delete
this scaffold note and the `source:gdrive-pending` label on the tracking issue.

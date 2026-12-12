# ARIS research log

## 2026-11-18 Topic lock

Reuse prior topic: **Privacy-Preserving Vector Retrieval for RAG** (HNSW vs CKKS vs LWE-PIR).

Decision: full ARIS pipeline with **fresh experiments** (do not skip; prior `paper-pq-pir` results are reference only).

Next: user invokes ARIS `experiment-bridge` skill (Agent-direct experiment files removed).

## 2026-11-18 experiment-bridge complete

Invoked `@aris/skills/experiment-bridge/SKILL.md` with real-data priority.
Encoder: sentence-transformers MiniLM on 20 Newsgroups (dim 384).
B0–B4 done under `paper-artifacts/code/` + `results/`.
See `aris-state/refine-logs/EXPERIMENT_RESULTS.md`.

Next: narrative report, then CVPR `paper-writing`.

## 2026-11-18 result audit + narrative

Audit: no blocking bugs; caveats (unequal n, E2E CKKS timing, simplified LWE, drop HE-recall claim) recorded.
Wrote `NARRATIVE_REPORT.md`. Next: `paper-writing — venue: CVPR`.

## 2026-11-18 scale-up option 2

HNSW/LWE → n=5000; CKKS → n=2000. Matched-n ratio ≈7.8e4×. Narrative/results refreshed.

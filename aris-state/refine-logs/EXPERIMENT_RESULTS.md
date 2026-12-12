# Experiment Results

**Date**: 2026-11-18  
**Plan**: `refine-logs/EXPERIMENT_PLAN.md`  
**Latest bridge call**: gap-check B0–B3 (no re-run; artifacts already valid)  
**Data**: 20 Newsgroups + MiniLM (dim=384)  
**Scale**: HNSW/LWE n=5000; CKKS n=2000  
**Raw**: `paper-artifacts/results/*.json`

## Gap check (this call)

| Block | Required artifacts | Status | Action |
|-------|-------------------|--------|--------|
| B0 | `*_sanity.json` ×3 | OK | none |
| B1 | `*_main.json` ×3 | OK (n=5000/2000/5000) | none |
| B2 | `scaling_hnsw_ckks.json` | OK (7 rows) | none |
| B3 | `hnsw_ef_sweep.json`, `ckks_poly_sweep.json` | OK | none |
| B4 | `real_data_b4.json` | OK | not re-run (per user) |

Integrity: encoders=sentence-transformers; CKKS latency mono in N; recalls in [0,1]; LWE recon err small. **No blocking issues. No numbers invented.**

## M1 Main (Table 1)

| Route | n_base | Latency | Quality | Bandwidth |
|-------|--------|---------|---------|-----------|
| HNSW | 5000 | 0.3129 ms | Recall@10=0.978 | — |
| CKKS | 2000 | 18.4681 s E2E | Recall@10=1.0 | Q≈327 KB; R≈470.72 MB |
| LWE-PIR | 5000 | server 6.3853 ms | L2 err=0.000133 | Q≈20.5 MB; R≈1.6 MB |

Matched n=2000: HNSW 0.2372 ms vs CKKS 18.4681 s ≈ **7.8×10⁴×**.

## M2 Scaling

See `scaling_hnsw_ckks.json` (n=100…2000 for both; HNSW n=5000 without CKKS).

## M3 Sweeps

- HNSW ef @5000: `hnsw_ef_sweep.json` (ef 50→400: 0.114→0.510 ms; recall 0.974→0.980)
- CKKS poly: `ckks_poly_sweep.json` (8192 / 16384)

## Caveats

- CKKS timing is end-to-end; LWE-PIR is simplified educational PIR.
- Main-table n differs by design (option 2); cite matched n=2000 for speed ratio.

## Ready for Workflow 2 / 3

Must-run B0–B3: **complete**. B4: **complete** (not touched this call).  
Next (when you choose): narrative already exists → `paper-writing — venue: CVPR`.

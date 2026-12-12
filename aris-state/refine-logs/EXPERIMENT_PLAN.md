# Experiment Plan

Prior results in `../paper-pq-pir/results/` are reference only. This workspace runs under `paper-artifacts/`.

## Data

- **Used**: 20 Newsgroups + sentence-transformers `all-MiniLM-L6-v2` (dim 384)
- Fallback (if HF unavailable): TF-IDF max_features=512
- Metrics: latency, QPS, Recall@10, query/response size, L2 recon error (PIR)

## Blocks

### B0 Sanity (MUST) — DONE
- Tiny HNSW + CKKS + LWE-PIR smoke test → `results/*_sanity.json`

### B1 Main comparison (MUST) — DONE
- HNSW n=5000 / CKKS n=2000 / LWE-PIR n=5000
- → `hnsw_main.json`, `ckks_main.json`, `lwe_pir_main.json`
- Matched-n HNSW@2000 → `hnsw_matched_n2000.json`

### B2 Scaling (MUST) — DONE
- HNSW vs CKKS across N∈{100,200,300,500,1000,2000}; HNSW also n=5000
- → `scaling_hnsw_ckks.json`

### B3 Parameter / quality knobs (MUST) — DONE
- HNSW ef sweep @ n=5000 → `hnsw_ef_sweep.json`
- CKKS poly_modulus_degree sweep → `ckks_poly_sweep.json`

### B4 Real data (MUST) — DONE
- All blocks use real 20 Newsgroups dense embeddings → `real_data_b4.json`
- Do not re-run unless results broken

## Run order

B0 → B1 → B2 → B3 → B4 (complete; scale-up via `code/run_scaleup.py`)

## Code location

`paper-artifacts/code/`

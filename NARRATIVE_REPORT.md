# Narrative Report: Privacy-Preserving Vector Retrieval for RAG

## Core Story

Retrieval-Augmented Generation (RAG) looks up nearest neighbors in an embedding database. When queries or documents are sensitive, the server should learn as little as possible about what the client searches for. Classical private information retrieval (PIR) hides an *index* but does not perform similarity search; fully homomorphic encryption (FHE) can evaluate similarity under encryption but is expensive; plaintext approximate nearest neighbor (ANN) indexes such as HNSW are fast but expose the query.

This work measures that gap on a **real** text corpus (20 Newsgroups encoded with `all-MiniLM-L6-v2`) under three primitive routes, without graph/partition accelerators from recent private-ANN systems:

1. **Plaintext HNSW** — performance and recall upper bound  
2. **CKKS encrypted-query full-scan similarity** (TenSEAL) — query-private ANN semantics  
3. **Simplified LWE-PIR** — query-private *exact-index* fetch only  

**Main finding (scale-up option 2):** at n=5000, HNSW stays ~0.31 ms with Recall@10=0.978; at n=2000, naive CKKS similarity keeps Recall@10=1.0 but costs ~18.5 s end-to-end and ~471 MB response per query (~7.8×10⁴× slower than matched-n HNSW); LWE-PIR at n=5000 needs ~6.4 ms server time for exact-index fetch with small reconstruction error, but cannot express ANN. The numbers motivate structured private ANN rather than naive full scans.

## Claims

1. **HNSW is a strong plaintext baseline on real RAG-like vectors.** At n=5000, dim=384: mean latency 0.31 ms, Recall@10=0.978 (`hnsw_main.json`).

2. **Naive CKKS full-scan similarity is orders of magnitude slower and communication-heavy.** At n=2000: mean E2E latency 18.47 s, query ≈327 KB, response ≈471 MB, Recall@10=1.0 (`ckks_main.json`). Matched n=2000 HNSW is 0.24 ms → ≈7.8×10⁴× (`hnsw_matched_n2000.json`).

3. **Under full scan, CKKS cost grows roughly linearly with database size.** For n ∈ {100…2000}: latency 0.94→18.47 s; response 23.5→471 MB (`scaling_hnsw_ckks.json`).

4. **Simplified LWE-PIR is much cheaper than naive CKKS for exact-index retrieval, but has no ANN semantics.** At n=5000: server ≈6.4 ms, L2 err ≈1.3×10⁻⁴; query ≈20.5 MB (`lwe_pir_main.json`).

5. **Parameter knobs behave as expected.** At n=5000, larger HNSW `ef` raises latency (0.11→0.51 ms for ef 50→400) with recall already high; larger CKKS poly (8192→16384) inflates cost (`hnsw_ef_sweep.json`, `ckks_poly_sweep.json`).

**Dropped:** “approximate HE may reduce recall” — not supported (CKKS Recall@10=1.0).

## Experiments

### Setup

- **Dataset**: 20 Newsgroups (headers/footers/quotes removed)  
- **Encoder**: `sentence-transformers/all-MiniLM-L6-v2`, L2-normalized, dim=384  
- **Scale**: HNSW/LWE n=5000; CKKS n≤2000 (CPU)  
- **Hardware**: local CPU  
- **Code / results**: `paper-artifacts/code/`, `paper-artifacts/results/*.json`  
- **Ground truth**: plaintext brute-force top-k on the same vectors  
- **Caveats**: CKKS latency is E2E; LWE-PIR is educational float PIR; main-table n differs by design (option 2)

### Experiment 1: Main three-route comparison (Table 1)

| Route | n_base | Latency | Quality | Bandwidth (approx.) |
|-------|--------|---------|---------|---------------------|
| Plaintext HNSW | 5000 | 0.31 ms | Recall@10=0.978 | — |
| CKKS full-scan | 2000 | 18.47 s (E2E) | Recall@10=1.0 | Q≈327 KB; R≈471 MB |
| LWE-PIR exact index | 5000 | server 6.39 ms | L2 err≈1.3e-4 | Q≈20.5 MB; R≈1.6 MB |

**Matched-n latency:** n=2000 → HNSW 0.24 ms vs CKKS 18.47 s (≈7.8×10⁴×).

### Experiment 2: Scaling HNSW vs CKKS (Figure 1)

| n_base | HNSW ms | CKKS s | CKKS response MB |
|--------|---------|--------|------------------|
| 100 | 0.026 | 0.94 | 23.5 |
| 500 | 0.110 | 4.63 | 117.7 |
| 1000 | 0.167 | 9.22 | 235.4 |
| 2000 | 0.24 | 18.47 | 470.7 |
| 5000 | 0.31 | — | — |

### Experiment 3: HNSW ef sweep @ n=5000 (Figure 2)

| ef | latency ms | Recall@10 |
|----|------------|-----------|
| 50 | 0.114 | 0.974 |
| 100 | 0.179 | 0.978 |
| 200 | 0.289 | 0.978 |
| 400 | 0.510 | 0.980 |

### Experiment 4: CKKS polynomial degree sweep (Figure 3)

| poly_modulus_degree | latency s (n=80) | query KB | response MB |
|---------------------|------------------|----------|-------------|
| 8192 | 0.75 | 327 | 18.8 |
| 16384 | 2.64 | 836 | 52.6 |

## Figures

1. **Figure 1**: CKKS latency & response size vs n (through 2000); HNSW ms on secondary axis including n=5000.  
2. **Figure 2**: HNSW latency / Recall@10 vs ef at n=5000.  
3. **Figure 3**: CKKS poly 8192 vs 16384 cost.  
4. **Table 1**: Main three-route comparison with matched-n footnote.  
5. **Figure 4 (optional)**: Three-route trust / semantics diagram.

## Limitations

- CKKS not run at n=5000 (CPU/memory for ~GB-scale responses).  
- Single corpus/encoder; no multi-seed variance.  
- LWE-PIR is a simplified cost model.  
- No head-to-head vs Pacmann/Panther/PIR-RAG (those avoid naive full scans).  

## Ready for paper-writing

- Claims 1–5 backed by updated `results/*.json`.  
- Venue: **CVPR** (course).  
- Next: `@aris/skills/paper-writing/SKILL.md`.

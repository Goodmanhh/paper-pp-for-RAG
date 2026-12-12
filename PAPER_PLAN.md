# PAPER_PLAN — Privacy-Preserving Vector Retrieval for RAG

**Venue:** CVPR 2026 (course) · **Assurance:** draft · **Illustration:** figurespec

## Title

Measuring the Cost of Privacy-Preserving Vector Retrieval for RAG: HNSW vs.\ CKKS vs.\ LWE-PIR

## Claims–Evidence Matrix

| Claim | Evidence |
|-------|----------|
| C1 HNSW fast + high recall on real vectors | `hnsw_main.json` n=5000 |
| C2 CKKS far slower + bandwidth-heavy | `ckks_main.json` n=2000; matched `hnsw_matched_n2000.json` |
| C3 CKKS cost ~linear in n | `scaling_hnsw_ckks.json` |
| C4 LWE-PIR cheap for exact index, no ANN | `lwe_pir_main.json` |
| C5 Parameter knobs as expected | `hnsw_ef_sweep.json`, `ckks_poly_sweep.json` |

## Sections

1. Abstract  
2. Introduction  
3. Related Work  
4. Problem Setup and Three Routes  
5. Experiments  
6. Discussion and Limitations  
7. Conclusion  

## Figures / Tables

| ID | Content | Source |
|----|---------|--------|
| Fig routes | Three-route schematic | figurespec |
| Fig main | Latency (log) + communication | main JSONs |
| Fig scaling | Latency & response vs n | scaling JSON |
| Fig ef | HNSW ef sweep | ef sweep |
| Fig poly | CKKS poly cost | poly sweep |
| Fig quality | Recall / L2 err | main JSONs |
| Table 1 | Main three-route comparison | main JSONs |
| Table 2 | Scaling summary | scaling JSON |

## Reviewer

Codex MCP / GPT-6-Astra: **REVIEW_UNAVAILABLE** (draft assurance; proceed).

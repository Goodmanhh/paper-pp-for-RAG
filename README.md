# Measuring the Cost of Privacy-Preserving Vector Retrieval for RAG

Code and measured results for the paper *Measuring the Cost of Privacy-Preserving Vector Retrieval for RAG: HNSW vs. CKKS vs. LWE-PIR*.

Every number in the paper comes from a JSON file in `results/`. The workload is 20 Newsgroups embedded with `sentence-transformers/all-MiniLM-L6-v2` (dimension 384).

## Main results

| Route | n | Latency | Quality | Communication |
|---|---:|---|---|---|
| Plaintext HNSW | 5000 | 0.3129 ms (p95 0.4034 ms), 3196 QPS | Recall@10 = 0.978 | — |
| Plaintext HNSW, matched n | 2000 | 0.2372 ms, 4216 QPS | Recall@10 = 0.984 | — |
| CKKS full scan, N=8192 | 2000 | 18.64 s end-to-end | Recall@10 = 1.0 | query 327 KB, response 471 MB |
| LWE-PIR, exact index | 5000 | server 6.39 ms, client encrypt 0.005 s | L2 error 1.33e-4 | query 20.5 MB, response 1.6 MB |

At matched n=2000, CKKS is about 7.9×10^4 times slower than HNSW. Source files: `results/hnsw_main.json`, `results/hnsw_matched_n2000.json`, `results/ckks_main.json`, `results/lwe_pir_main.json`.

## Layout

- `code/` — experiment scripts
- `results/` — JSON files cited by the paper
- `paper/` — CVPR 2026 LaTeX source

## Reproduce

```bash
python3 -m pip install -r requirements.txt
python3 code/run_scaleup.py
python3 code/run_supplement.py
MPLBACKEND=Agg python3 code/make_figures.py
```

`run_scaleup.py` writes the main comparison, the n-sweep, and the HNSW `ef` sweep. `run_supplement.py` repeats three seeds and refreshes the CKKS timing breakdown. CKKS is a CPU full scan and takes several minutes per setting. Re-running on another machine changes wall-clock latency; the JSON files in this repository are the measurements reported in the paper.

## Requirements

Python 3.10+, `numpy`, `scikit-learn`, `hnswlib`, `tenseal`, `sentence-transformers`, `matplotlib`. The first dense-encoder run downloads `sentence-transformers/all-MiniLM-L6-v2`.

# PAPER_ACCEPTANCE_CONTRACT (draft assurance)

**Reviewer negotiation:** REVIEW_UNAVAILABLE (no Codex MCP). Executor self-contract below.

## Testable assertions

1. Abstract latency/recall/bandwidth numbers match `hnsw_main.json`, `ckks_main.json`, `lwe_pir_main.json`.
2. Matched-$n$ speed ratio uses `hnsw_matched_n2000.json` and `ckks_main.json`.
3. Table 1 n values are 5000 / 2000 / 5000 respectively.
4. Scaling table rows exist in `scaling_hnsw_ckks.json`.
5. Figure files exist: `fig_routes`, `fig_main_multidim`, `fig_quality`, `fig_scaling`, `fig_hnsw_ef`, `fig_ckks_poly` (pdf).
6. Paper states CKKS latency is end-to-end.
7. Paper states LWE-PIR is simplified / not production crypto.
8. Paper does not claim HE reduces recall.
9. Related work cites PIR, HNSW, CKKS, and ≥1 private-ANN system.
10. Limitations section names ≥3 real limitations.
11. Venue packaging uses CVPR review style (`cvpr.sty`).
12. No number appears that is absent from results JSON or narrative fidelity probe.
13. Title/abstract mention the three routes.
14. Code path `paper-artifacts/code/` is mentioned for reproducibility.
15. Assurance file is `draft`.

## Disputed
None (no external reviewer).

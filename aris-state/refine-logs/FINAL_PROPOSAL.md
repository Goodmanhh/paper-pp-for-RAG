# Final Proposal

## Problem

RAG retrieves nearest neighbors over embeddings. Queries and corpora can be sensitive. Classical PIR hides indices but not similarity search; SE targets keywords. The practical cost of naive privacy-preserving vector retrieval for RAG is still under-measured in a simple, reproducible three-route setting.

## Proposal

Run a controlled experimental evaluation of three routes on the same embedding workload:

| Route | Mechanism | Role |
|-------|-----------|------|
| Plaintext HNSW | hnswlib ANN | Performance / quality upper bound |
| CKKS similarity | TenSEAL encrypted query, plaintext DB, full-scan inner products | Query-private ANN semantics |
| LWE-PIR | Simplified Regev/LWE exact-index PIR | Query-private exact fetch |

## Expected claims (to be supported only after fresh runs)

1. HNSW is fast and high-recall for RAG-like vectors.
2. Naive CKKS full-scan similarity is far slower and communication-heavy.
3. CKKS cost grows roughly with database size under full scan.
4. LWE-PIR is cheaper than naive CKKS for exact index fetch but cannot express ANN.
5. On real embeddings, approximate HE may also reduce recall.

## Deliverables

- Fresh experiment code + results under ARIS artifact flow
- `NARRATIVE_REPORT.md`
- CVPR-format paper in `paper-artifacts/paper/`
- GitHub code link

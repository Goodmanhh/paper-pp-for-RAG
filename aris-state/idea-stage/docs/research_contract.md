# Research Contract

## Active idea

Privacy-preserving vector retrieval for RAG under three routes:
1. plaintext HNSW (ANN upper bound)
2. CKKS encrypted query similarity (full-scan HE)
3. simplified LWE-PIR (exact-index query privacy)

## Research questions

1. How much slower is privacy-preserving retrieval than plaintext ANN?
2. Does privacy protection reduce Recall@k?
3. What are communication and client-storage costs?

## Constraints

- Venue template: CVPR (course)
- Must have code link + experimental results
- Prefer CPU-reproducible baselines; GPU optional
- Use ARIS full pipeline: plan → implement/run experiments → narrative → paper
- Do not skip experiments; regenerate results under this workspace's artifact flow

## Out of scope

- Full reimplementation of Pacmann/Panther-scale private graph ANN
- New cryptographic assumption or security proof as the main contribution

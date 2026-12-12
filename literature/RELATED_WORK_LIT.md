# Literature Supplement: Privacy-Preserving Vector Retrieval for RAG

Generated via ARIS `research-lit` (web sources).  
Topic aligned with this project: compare plaintext HNSW, CKKS encrypted similarity, and LWE-PIR exact-index retrieval for RAG-style embeddings.

**Local library:** no `papers/` / `literature/` PDFs beyond this note.  
**Zotero / Obsidian / S2 API:** not configured; skipped.

---

## How this maps to your paper

Your draft Related Work is still high-level (PIR systems + SE + HE). The papers below fill three gaps:

1. **Private ANN / PNNS** that actually target nearest-neighbor semantics (beyond exact PIR).
2. **Privacy-preserving RAG** end-to-end systems.
3. **HE / AHE similarity search** that explain why naive full-scan CKKS is costly (matches your experimental claim).

Use them to rewrite Related Work into four subsections: PIR baselines, private ANN, encrypted similarity / HE, privacy-preserving RAG.

---

## A. Foundations (keep / cite first)

| Paper | Why cite |
|-------|----------|
| Lewis et al., RAG, NeurIPS 2020 | Defines the RAG retrieval setting |
| Malkov & Yashunin, HNSW, TPAMI 2020 (arXiv:1603.09320) | Your plaintext ANN baseline |
| Cheon et al., CKKS, ASIACRYPT 2017 | Your HE route |
| Chor et al., PIR, JACM 1998 | Classical PIR definition |
| Henzinger et al., SimplePIR, USENIX Security 2023 | Modern LWE PIR performance reference |
| Menon & Wu, Spiral / YPIR lineage | Exact-index PIR progress (from your survey) |
| Henzinger et al., Tiptoe, SOSP 2023 | Private web search via embedding + LHE inner products; closest classical “semantic private search” baseline |

---

## B. Private ANN (highest priority for your gap claim)

These show the field is moving from “exact PIR” to “private nearest neighbor,” which sharpens your contribution: you measure the naive three-route gap that these systems try to close.

| Paper | Venue / ID | Core idea | Relevance to you |
|-------|------------|-----------|------------------|
| **Pacmann** (Zhou, Shi, Fanti) | ICLR 2025; ePrint 2024/1600 | Client runs graph ANN; fetches neighbors via client-preprocessing PIR (Piano-style) | Best citation for “PIR + HNSW-like graph”; contrasts your LWE-PIR exact-index route |
| **Amora** | arXiv:2610.21174 | SimplePIR over partitioned graph; cuts Pacmann online communication 93–99% | Shows communication, not only compute, is the bottleneck |
| **Panther** (Li et al.) | CCS 2025; ePrint 2024/1774 | Single-server private ANNS via PIR + SS + GC + HE; 10M points ~18 s, 284 MB | Strong SOTA single-server private ANN system paper |
| **Wally** | arXiv:2406.06761 (v7+) | Batched private NNS with DP fake queries + SHE; Apple PNNS lineage | Industrial-scale private NNS; pairs with Apple HE blog |
| **MESS** | arXiv:2607.28999 | Multi-graph HNSW over LSH + randomized response; privacy without full HE/ORAM | Alternative privacy model (perturbation) vs crypto |
| **Billion-scale FHE NNS** | arXiv:2608.21131 | FHE query + hierarchy/rank reduction on GPU; ~2–6 s @ ~0.9 Recall@10 on 1B | Shows encrypted ANN can scale with structure; your full-scan CKKS is the lower bound they avoid |

**Suggested one-sentence positioning:**  
Prior private-ANN systems add index structure (graph/partition/hierarchy) on top of PIR or HE. Our evaluation isolates the three primitive routes without those structures, quantifying the cost that motivates such designs.

---

## C. Encrypted similarity / vector DB (supports CKKS findings)

| Paper | Venue / ID | Core idea | Relevance |
|-------|------------|-----------|-----------|
| **A Note on Efficient PP Similarity Search** | arXiv:2502.14291 | AHE (not FHE) suffices for inner-product similarity when one side is plaintext | Explains why your CKKS full scan is heavier than necessary; good related-work contrast |
| **FRAG** | arXiv:2410.13272 | Federated encrypted ANN for collaborative RAG; single-key HE + multiplicative caching | Multi-party / vector-DB angle |
| Apple ML Research: Combining ML and HE | Apple blog 2024/25 | BFV + PNNS/Wally for private embedding search in production | Industrial evidence that HE+ANN is deployable with careful systems design |

---

## D. Privacy-preserving RAG (directly on-topic)

| Paper | Venue / ID | Core idea | Relevance |
|-------|------------|-----------|-----------|
| **PIR-RAG** | arXiv:2509.21325 | Cluster centroids public; client PIR-retrieves a cluster, then local rerank | Closest “PIR for RAG” systems paper to your LWE-PIR discussion |
| **PRAG** | arXiv:2604.26525 | End-to-end PP-RAG; CKKS-friendly retrieval + optional interactive ranking; reports ~72–74% recall | Direct competitor framing for encrypted RAG retrieval |
| **ShieldRAG** | ICASSP 2026 (DOI 10.1109/icassp55912.2026.11462131) | Inner-product FE + LSH for encrypted ANN in cloud RAG | FE+LSH alternative to CKKS/PIR |
| **Shadow Queries (Shaq)** | arXiv:2609.04767 | Replace doc embeddings with generated shadow-query embeddings to blunt embedding inversion | Orthogonal defense (not crypto retrieval); useful “threats beyond server curiosity” paragraph |

---

## E. Closest-prior-work table (for paper / novelty)

| Work | Query privacy | ANN semantics | Avoids full DB scan | Your relation |
|------|---------------|---------------|---------------------|---------------|
| SimplePIR / classical PIR | Yes (index) | No | Hint/preprocess, still exact-index | Your LWE-PIR route |
| Naive CKKS similarity | Yes (embedding) | Yes | No | Your CKKS route |
| Tiptoe | Yes | Approx. (embedding search) | No (linear server work) | Semantic private search ancestor |
| Pacmann / Amora / Panther | Yes | Yes | Yes (graph/partition) | Structured private ANN SOTA |
| PIR-RAG / PRAG / ShieldRAG | Yes (variants) | Yes (RAG-oriented) | Partially | End-to-end PP-RAG |
| **This work** | Compared across routes | Measured | Shows cost without structure | Experimental baseline comparison |

---

## F. Recommended citations to add first (minimal set)

If page limit is tight, add these **8** first:

1. Lewis et al. RAG (NeurIPS 2020)  
2. Malkov & Yashunin HNSW  
3. Cheon et al. CKKS  
4. Henzinger et al. SimplePIR  
5. Henzinger et al. Tiptoe  
6. Pacmann (ICLR 2025)  
7. Panther (CCS 2025) or Wally  
8. PIR-RAG or PRAG  

Then expand with Amora, FRAG, AHE note, ShieldRAG as space allows.

---

## G. Suggested Related Work paragraph (draft, editable)

Private information retrieval has become practical for exact-index and keyword queries, with systems such as SimplePIR achieving memory-bandwidth-bound online throughput. Semantic private search begins with systems like Tiptoe, which reduce text search to embedding nearest-neighbor scoring under linearly homomorphic encryption, but still require work linear in the corpus. Recent private ANN protocols close part of this gap by combining PIR with graph or partitioned indexes: Pacmann lets the client traverse an ANN graph while privately fetching neighbors; Amora amortizes SimplePIR over partitions to cut communication; Panther integrates PIR with secret sharing and garbled circuits for single-server ANNS at million-scale. In parallel, privacy-preserving RAG systems such as PIR-RAG, PRAG, and ShieldRAG target end-to-end retrieval for generation workloads using clustering, CKKS-friendly scoring, or functional encryption with LSH. Homomorphic similarity search remains costly when applied as a full-database scan; additive-HE variants and hierarchical encrypted routing aim to reduce that cost. What remains under-measured is the raw three-way trade-off among plaintext ANN, naive encrypted similarity, and exact-index PIR under a common embedding workload. This paper provides that experimental baseline.

---

## Sources used

- Web search (arXiv / OpenReview / DOI / ePrint / Apple ML Research)  
- Project files: `README.md`, `docs/research-log.md`, `arxiv/main.tex`  

**Not verified by downloading full PDFs.** Before camera-ready, cross-check author lists, page numbers, and venue versions (prefer published ICLR/CCS/SOSP over arXiv-only when available).

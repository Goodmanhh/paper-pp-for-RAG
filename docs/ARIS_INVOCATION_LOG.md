# ARIS 调用记录（可上交）

> 说明：Cursor 里**不会自动**生成官方 ARIS 调用台账。只有当你（或 Agent）按 `SKILL.md` 执行，并把产物写进本仓库时，才形成可提交证据。本文件用于人工/Agent 追加每次调用。

## 规则

| 算不算调用 ARIS | 条件 |
|-----------------|------|
| 是 | 提示词里 `@aris/skills/<name>/SKILL.md`，并按技能流程产出文件 |
| 否 | 普通聊天改代码，未引用任何 skill、也无状态文件 |

上交建议打包：`docs/` + `aris-state/` + `literature/` + `results/` + `paper/` + 本日志。

---

## 2026-11-18

### 1. research-lit
- Skill: `aris/skills/research-lit/SKILL.md`
- Input: topic = privacy-preserving vector retrieval for RAG
- Output: `literature/RELATED_WORK_LIT.md`, `literature/related_work.bib`
- Status: done

### 2. topic lock (idea-stage artifacts)
- Skills referenced: idea-stage / proposal conventions from ARIS project-files guide
- Output: `aris-state/idea-stage/*`, `refine-logs/FINAL_PROPOSAL.md`, `EXPERIMENT_PLAN.md`
- Status: done (topic reused)

### 3. experiment-bridge
- Skill: `aris/skills/experiment-bridge/SKILL.md`
- Constants: `CODE_REVIEW: false`, `AUTO_DEPLOY: true`, `SANITY_FIRST: true`
- User overrides: prefer real 20 Newsgroups; dense via sentence-transformers if downloadable; three routes HNSW/CKKS/LWE-PIR; write under `paper-artifacts/`; do not reuse `../paper-pq-pir/results`
- Code: `code/data_real.py`, `run_hnsw.py`, `run_ckks.py`, `run_lwe_pir.py`, `run_all.py`
- Results: `results/*.json` (B0–B4)
- Summary: `aris-state/refine-logs/EXPERIMENT_RESULTS.md`, `EXPERIMENT_TRACKER.md`
- Encoder used: `sentence-transformers/all-MiniLM-L6-v2` (dim 384)
- Status: **done**

### 4. analyze-results / experiment audit
- Skill referenced: `aris/skills/analyze-results/SKILL.md` (manual audit before narrative)
- Checks: JSON completeness, CKKS score fidelity, LWE recon, scaling monotonicity, matched-n latency, claim support
- Blocking issues: none
- Caveats written into `EXPERIMENT_RESULTS.md` § Audit
- Status: **done**

### 5. narrative report
- Input: `EXPERIMENT_RESULTS.md`, `FINAL_PROPOSAL.md`, `results/`, `RELATED_WORK_LIT.md`, `aris/docs/NARRATIVE_REPORT_EXAMPLE.md`
- Output: `paper-artifacts/NARRATIVE_REPORT.md`
- Note: dropped unsupported claim “HE reduces recall”
- Status: **done**

### 6. scale-up option 2
- Action: `code/run_scaleup.py` (+ embedding cache in `data_real.py`)
- Scale: HNSW/LWE n=5000; CKKS n=2000; matched HNSW n=2000; scaling through n=2000
- Wall time: ~5 min
- Updated: main JSONs, `EXPERIMENT_RESULTS.md`, `NARRATIVE_REPORT.md`
- Status: **done**

### 7. experiment-bridge (gap-fill B0–B3 only)
- Skill: `aris/skills/experiment-bridge/SKILL.md`
- Constants: `CODE_REVIEW: false`, `AUTO_DEPLOY: true`
- Request: only complete unfinished B0–B3; do not re-run B4; no paper; no fabricated numbers
- Finding: B0–B3 artifacts already present and integrity-checked; **no new experiment runs**
- Updated: `EXPERIMENT_PLAN.md`, `EXPERIMENT_TRACKER.md`, `EXPERIMENT_RESULTS.md` (gap-check table)
- Status: **done** (nothing left to run for B0–B3)

### 8. paper-writing (CVPR)
- Skill: `aris/skills/paper-writing/SKILL.md`
- Constants: `venue: CVPR`, `assurance: draft`, `illustration: figurespec`, `AUTO_PROCEED: false` (full pipeline run in one user message)
- Inputs: `NARRATIVE_REPORT.md`, `EXPERIMENT_RESULTS.md`, `results/`, literature bib
- Outputs:
  - `paper/main.tex`, `paper/main.pdf`
  - figures: `fig_routes`, `fig_main_multidim`, `fig_quality`, `fig_scaling`, `fig_hnsw_ef`, `fig_ckks_poly`
  - `PAPER_PLAN.md`, `PAPER_ACCEPTANCE_CONTRACT.md`
- Reviewer MCP: REVIEW_UNAVAILABLE (draft; skipped improvement-loop audits)
- Status: **done** (PDF compiled via tectonic)

### 9. supplementary experiments
- CKKS client/server/decrypt breakdown (`run_ckks.py` + refresh `ckks_main.json`)
- Multi-seed ×3 for HNSW/LWE/CKKS (`run_supplement.py`, `*_multiseed.json`)
- New figs: `fig_ckks_breakdown`, `fig_multiseed`; paper sections updated
- Status: **done**

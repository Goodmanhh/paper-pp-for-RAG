#!/usr/bin/env python3
"""Orchestrate B0–B4 experiment-bridge runs on real 20 Newsgroups data."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
RESULTS = CODE.parent / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
PY = sys.executable


def run(cmd: list[str]) -> None:
    print("\n===", " ".join(cmd), flush=True)
    subprocess.check_call(cmd, cwd=str(CODE))


def probe_dense() -> bool:
    try:
        from sentence_transformers import SentenceTransformer

        # Fail fast if HuggingFace is unreachable
        SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"Dense encoder unavailable ({e}); using TF-IDF")
        return False


def main():
    encoder = "dense" if probe_dense() else "tfidf"
    print(f"Using encoder={encoder}")

    # B0 sanity (tiny)
    run([
        PY, "run_hnsw.py", "--encoder", encoder, "--n-base", "100",
        "--n-queries", "10", "--tag", "sanity",
        "--out", str(RESULTS / "hnsw_sanity.json"),
    ])
    run([
        PY, "run_ckks.py", "--encoder", encoder, "--n-base", "40",
        "--n-queries", "2", "--poly-modulus-degree", "8192", "--tag", "sanity",
        "--out", str(RESULTS / "ckks_sanity.json"),
    ])
    run([
        PY, "run_lwe_pir.py", "--encoder", encoder, "--n-base", "100",
        "--n-queries", "5", "--K", "128", "--tag", "sanity",
        "--out", str(RESULTS / "lwe_pir_sanity.json"),
    ])

    # B1 main comparison
    run([
        PY, "run_hnsw.py", "--encoder", encoder, "--n-base", "2000",
        "--n-queries", "50", "--tag", "main",
        "--out", str(RESULTS / "hnsw_main.json"),
    ])
    run([
        PY, "run_ckks.py", "--encoder", encoder, "--n-base", "300",
        "--n-queries", "5", "--poly-modulus-degree", "8192", "--tag", "main",
        "--out", str(RESULTS / "ckks_main.json"),
    ])
    run([
        PY, "run_lwe_pir.py", "--encoder", encoder, "--n-base", "2000",
        "--n-queries", "20", "--K", "512", "--tag", "main",
        "--out", str(RESULTS / "lwe_pir_main.json"),
    ])

    # B2 scaling (HNSW + CKKS across N)
    scaling = []
    for n in [100, 200, 300]:
        out_h = RESULTS / f"hnsw_scale_n{n}.json"
        out_c = RESULTS / f"ckks_scale_n{n}.json"
        run([
            PY, "run_hnsw.py", "--encoder", encoder, "--n-base", str(n),
            "--n-queries", "20", "--tag", f"scale_n{n}", "--out", str(out_h),
        ])
        run([
            PY, "run_ckks.py", "--encoder", encoder, "--n-base", str(n),
            "--n-queries", "3", "--poly-modulus-degree", "8192",
            "--tag", f"scale_n{n}", "--out", str(out_c),
        ])
        h = json.loads(out_h.read_text())
        c = json.loads(out_c.read_text())
        scaling.append({
            "n_base": n,
            "hnsw_latency_ms_mean": h["latency_ms_mean"],
            "hnsw_recall_at_k": h["recall_at_k"],
            "ckks_latency_s_mean": c["latency_s_mean"],
            "ckks_recall_at_k": c["recall_at_k"],
            "ckks_response_ciphertext_mb": c["response_ciphertext_mb"],
            "encoder": h.get("encoder"),
        })
    (RESULTS / "scaling_hnsw_ckks.json").write_text(json.dumps(scaling, indent=2))

    # B3 parameter sweeps
    ef_rows = []
    for ef in [50, 100, 200, 400]:
        out = RESULTS / f"hnsw_ef{ef}.json"
        run([
            PY, "run_hnsw.py", "--encoder", encoder, "--n-base", "2000",
            "--n-queries", "50", "--ef", str(ef), "--tag", f"ef{ef}",
            "--out", str(out),
        ])
        r = json.loads(out.read_text())
        ef_rows.append({
            "ef": ef,
            "latency_ms_mean": r["latency_ms_mean"],
            "recall_at_k": r["recall_at_k"],
        })
    (RESULTS / "hnsw_ef_sweep.json").write_text(json.dumps(ef_rows, indent=2))

    poly_rows = []
    for poly in [8192, 16384]:
        out = RESULTS / f"ckks_poly{poly}.json"
        run([
            PY, "run_ckks.py", "--encoder", encoder, "--n-base", "80",
            "--n-queries", "2", "--poly-modulus-degree", str(poly),
            "--tag", f"poly{poly}", "--out", str(out),
        ])
        r = json.loads(out.read_text())
        poly_rows.append({
            "poly_modulus_degree": poly,
            "latency_s_mean": r["latency_s_mean"],
            "recall_at_k": r["recall_at_k"],
            "query_ciphertext_kb": r["query_ciphertext_kb"],
            "response_ciphertext_mb": r["response_ciphertext_mb"],
        })
    (RESULTS / "ckks_poly_sweep.json").write_text(json.dumps(poly_rows, indent=2))

    # B4 marker: main runs already use real data; write summary pointer
    b4 = {
        "status": "done",
        "note": "Main + scaling + sweeps all use 20 Newsgroups real embeddings",
        "encoder": encoder,
        "main_files": [
            "hnsw_main.json",
            "ckks_main.json",
            "lwe_pir_main.json",
        ],
    }
    (RESULTS / "real_data_b4.json").write_text(json.dumps(b4, indent=2))
    print("\nAll blocks finished. Results in", RESULTS)


if __name__ == "__main__":
    main()

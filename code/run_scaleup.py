#!/usr/bin/env python3
"""Scale-up suite: HNSW/LWE n=5000, CKKS n=2000 (option 2)."""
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


def main():
    encoder = "dense"
    print("Scale-up: HNSW/LWE n=5000, CKKS n=2000, encoder=dense")

    # Warm cache for largest split used
    run([
        PY, "data_real.py", "--encoder", encoder,
        "--n-base", "5000", "--n-queries", "50",
    ])

    # B1 main
    run([
        PY, "run_hnsw.py", "--encoder", encoder, "--n-base", "5000",
        "--n-queries", "50", "--tag", "main",
        "--out", str(RESULTS / "hnsw_main.json"),
    ])
    run([
        PY, "run_lwe_pir.py", "--encoder", encoder, "--n-base", "5000",
        "--n-queries", "20", "--K", "512", "--tag", "main",
        "--out", str(RESULTS / "lwe_pir_main.json"),
    ])
    run([
        PY, "run_ckks.py", "--encoder", encoder, "--n-base", "2000",
        "--n-queries", "3", "--poly-modulus-degree", "8192", "--tag", "main",
        "--out", str(RESULTS / "ckks_main.json"),
    ])

    # Matched-n reference at n=2000 for fair HNSW vs CKKS
    run([
        PY, "run_hnsw.py", "--encoder", encoder, "--n-base", "2000",
        "--n-queries", "50", "--tag", "matched_n2000",
        "--out", str(RESULTS / "hnsw_matched_n2000.json"),
    ])

    # B2 scaling (extended)
    scaling = []
    # keep prior small points if present
    for n in [100, 200, 300, 500, 1000, 2000]:
        out_h = RESULTS / f"hnsw_scale_n{n}.json"
        if not out_h.exists() or n >= 500:
            run([
                PY, "run_hnsw.py", "--encoder", encoder, "--n-base", str(n),
                "--n-queries", "20", "--tag", f"scale_n{n}", "--out", str(out_h),
            ])
        # CKKS only up to 2000
        out_c = RESULTS / f"ckks_scale_n{n}.json"
        if n <= 2000 and (not out_c.exists() or n >= 500):
            nq = 3 if n >= 500 else 3
            run([
                PY, "run_ckks.py", "--encoder", encoder, "--n-base", str(n),
                "--n-queries", str(nq), "--poly-modulus-degree", "8192",
                "--tag", f"scale_n{n}", "--out", str(out_c),
            ])
        h = json.loads(out_h.read_text())
        row = {
            "n_base": n,
            "hnsw_latency_ms_mean": h["latency_ms_mean"],
            "hnsw_recall_at_k": h["recall_at_k"],
            "encoder": h.get("encoder"),
        }
        if out_c.exists():
            c = json.loads(out_c.read_text())
            row.update({
                "ckks_latency_s_mean": c["latency_s_mean"],
                "ckks_recall_at_k": c["recall_at_k"],
                "ckks_response_ciphertext_mb": c["response_ciphertext_mb"],
            })
        scaling.append(row)

    # HNSW-only at 5000
    out_h5 = RESULTS / "hnsw_scale_n5000.json"
    run([
        PY, "run_hnsw.py", "--encoder", encoder, "--n-base", "5000",
        "--n-queries", "50", "--tag", "scale_n5000", "--out", str(out_h5),
    ])
    h5 = json.loads(out_h5.read_text())
    scaling.append({
        "n_base": 5000,
        "hnsw_latency_ms_mean": h5["latency_ms_mean"],
        "hnsw_recall_at_k": h5["recall_at_k"],
        "encoder": h5.get("encoder"),
        "ckks": "not_run (CPU full-scan budget)",
    })
    (RESULTS / "scaling_hnsw_ckks.json").write_text(json.dumps(scaling, indent=2))

    # B3 ef sweep at n=5000
    ef_rows = []
    for ef in [50, 100, 200, 400]:
        out = RESULTS / f"hnsw_ef{ef}.json"
        run([
            PY, "run_hnsw.py", "--encoder", encoder, "--n-base", "5000",
            "--n-queries", "50", "--ef", str(ef), "--tag", f"ef{ef}",
            "--out", str(out),
        ])
        r = json.loads(out.read_text())
        ef_rows.append({
            "ef": ef,
            "n_base": 5000,
            "latency_ms_mean": r["latency_ms_mean"],
            "recall_at_k": r["recall_at_k"],
        })
    (RESULTS / "hnsw_ef_sweep.json").write_text(json.dumps(ef_rows, indent=2))

    b4 = {
        "status": "done",
        "scale": "option2",
        "hnsw_lwe_n": 5000,
        "ckks_n": 2000,
        "encoder": "sentence-transformers/all-MiniLM-L6-v2",
        "main_files": ["hnsw_main.json", "ckks_main.json", "lwe_pir_main.json"],
        "matched": "hnsw_matched_n2000.json",
    }
    (RESULTS / "real_data_b4.json").write_text(json.dumps(b4, indent=2))
    print("\nScale-up finished.", RESULTS)


if __name__ == "__main__":
    main()

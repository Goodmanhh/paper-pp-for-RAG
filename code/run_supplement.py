#!/usr/bin/env python3
"""Supplementary experiments: CKKS timing breakdown + multi-seed error bars."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parent
RESULTS = CODE.parent / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
PY = sys.executable
SEEDS = [42, 43, 44]


def run(cmd: list[str]) -> None:
    print("\n===", " ".join(cmd), flush=True)
    subprocess.check_call(cmd, cwd=str(CODE))


def summarize(rows: list[dict], keys: list[str]) -> dict:
    out = {"n_seeds": len(rows), "seeds": [r.get("seed") for r in rows]}
    for k in keys:
        vals = [float(r[k]) for r in rows]
        out[f"{k}_mean"] = round(float(np.mean(vals)), 6)
        out[f"{k}_std"] = round(float(np.std(vals, ddof=1) if len(vals) > 1 else 0.0), 6)
        out[f"{k}_values"] = vals
    return out


def main():
    # 1) Refresh CKKS main with client/server/decrypt breakdown (n=2000)
    out_main = RESULTS / "ckks_main.json"
    run([
        PY, "run_ckks.py", "--encoder", "dense", "--n-base", "2000",
        "--n-queries", "3", "--poly-modulus-degree", "8192", "--tag", "main",
        "--seed", "42", "--out", str(out_main),
    ])

    # 2) Multi-seed HNSW @5000
    hnsw_rows = []
    for s in SEEDS:
        out = RESULTS / f"hnsw_seed{s}.json"
        run([
            PY, "run_hnsw.py", "--encoder", "dense", "--n-base", "5000",
            "--n-queries", "50", "--tag", f"seed{s}", "--seed", str(s),
            "--out", str(out),
        ])
        hnsw_rows.append(json.loads(out.read_text()))
    hnsw_sum = summarize(hnsw_rows, ["latency_ms_mean", "recall_at_k", "qps", "build_seconds"])
    hnsw_sum["route"] = "plaintext-hnsw"
    hnsw_sum["n_base"] = 5000
    (RESULTS / "hnsw_multiseed.json").write_text(json.dumps(hnsw_sum, indent=2))

    # 3) Multi-seed LWE @5000
    lwe_rows = []
    for s in SEEDS:
        out = RESULTS / f"lwe_pir_seed{s}.json"
        run([
            PY, "run_lwe_pir.py", "--encoder", "dense", "--n-base", "5000",
            "--n-queries", "20", "--K", "512", "--tag", f"seed{s}",
            "--seed", str(s), "--out", str(out),
        ])
        lwe_rows.append(json.loads(out.read_text()))
    lwe_sum = summarize(
        lwe_rows,
        ["server_compute_ms_mean", "client_encrypt_s_mean", "retrieval_error_l2", "query_bytes_mean"],
    )
    lwe_sum["route"] = "lwe-pir-exact-index"
    lwe_sum["n_base"] = 5000
    (RESULTS / "lwe_pir_multiseed.json").write_text(json.dumps(lwe_sum, indent=2))

    # 4) Multi-seed CKKS @2000 (2 queries × 3 seeds)
    ckks_rows = []
    for s in SEEDS:
        out = RESULTS / f"ckks_seed{s}.json"
        run([
            PY, "run_ckks.py", "--encoder", "dense", "--n-base", "2000",
            "--n-queries", "2", "--poly-modulus-degree", "8192",
            "--tag", f"seed{s}", "--seed", str(s), "--out", str(out),
        ])
        ckks_rows.append(json.loads(out.read_text()))
    ckks_sum = summarize(
        ckks_rows,
        [
            "latency_s_mean",
            "server_compute_s_mean",
            "client_encrypt_s_mean",
            "client_decrypt_s_mean",
            "recall_at_k",
            "response_ciphertext_mb",
        ],
    )
    ckks_sum["route"] = "ckks-inner-product"
    ckks_sum["n_base"] = 2000
    (RESULTS / "ckks_multiseed.json").write_text(json.dumps(ckks_sum, indent=2))

    # Combined summary for paper
    summary = {
        "ckks_breakdown_main": json.loads(out_main.read_text()),
        "hnsw_multiseed": hnsw_sum,
        "lwe_pir_multiseed": lwe_sum,
        "ckks_multiseed": ckks_sum,
    }
    (RESULTS / "supplement_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

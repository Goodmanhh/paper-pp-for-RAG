#!/usr/bin/env python3
"""Simplified LWE-PIR exact-index retrieval on real embeddings."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from data_real import load_embeddings

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

Q = 2**12
DELTA = 2**20


def lwe_pir_query(db: np.ndarray, idx: int, rng: np.random.Generator, K: int):
    n, _ = db.shape
    onehot = np.zeros(n, dtype=np.int64)
    onehot[idx] = 1

    t0 = time.perf_counter()
    s = rng.integers(0, Q, size=K, dtype=np.int64)
    A = rng.integers(0, Q, size=(n, K), dtype=np.int64)
    e = rng.integers(-3, 4, size=n, dtype=np.int64)
    b = (A.astype(np.float64) @ s.astype(np.float64) + e + DELTA * onehot)
    client_s = time.perf_counter() - t0
    query_bytes = A.nbytes + b.nbytes

    t0 = time.perf_counter()
    B_sel = b @ db
    A_sel = A.astype(np.float64).T @ db
    server_s = time.perf_counter() - t0
    response_bytes = B_sel.nbytes + A_sel.nbytes

    rec = (B_sel - A_sel.T @ s) / DELTA
    err = float(np.linalg.norm(rec - db[idx]))
    return client_s, server_s, err, query_bytes, response_bytes


def run(xb: np.ndarray, n_queries: int, K: int, seed: int):
    n, _ = xb.shape
    rng = np.random.default_rng(seed)
    client_times, server_times, errors = [], [], []
    q_bytes, r_bytes = [], []
    for _ in range(n_queries):
        idx = int(rng.integers(0, n))
        cs, ss, err, qb, rb = lwe_pir_query(xb, idx, rng, K)
        client_times.append(cs)
        server_times.append(ss)
        errors.append(err)
        q_bytes.append(qb)
        r_bytes.append(rb)
    return {
        "lwe_dim_K": K,
        "n_queries": n_queries,
        "client_encrypt_s_mean": round(float(np.mean(client_times)), 4),
        "server_compute_ms_mean": round(float(np.mean(server_times) * 1000), 4),
        "retrieval_error_l2": round(float(np.mean(errors)), 6),
        "query_bytes_mean": int(np.mean(q_bytes)),
        "response_bytes_mean": int(np.mean(r_bytes)),
        "semantics": "exact index only (no ANN similarity)",
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--encoder", default="tfidf", choices=["tfidf", "dense"])
    p.add_argument("--n-base", type=int, default=2000)
    p.add_argument("--n-queries", type=int, default=20)
    p.add_argument("--dim", type=int, default=512)
    p.add_argument("--K", type=int, default=512)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--tag", default="main")
    p.add_argument("--out", default="")
    args = p.parse_args()

    xb, _, meta = load_embeddings(
        encoder=args.encoder,
        n_base=args.n_base,
        n_queries=50,
        dim=args.dim,
        seed=args.seed,
    )
    metrics = run(xb, args.n_queries, args.K, args.seed + 7)
    result = {**meta, "route": "lwe-pir-exact-index", "tag": args.tag, **metrics}
    out = Path(args.out) if args.out else RESULTS / f"lwe_pir_{args.tag}.json"
    out.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

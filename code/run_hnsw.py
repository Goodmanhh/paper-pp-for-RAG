#!/usr/bin/env python3
"""Plaintext HNSW baseline on real 20 Newsgroups embeddings."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import hnswlib
import numpy as np

from data_real import load_embeddings

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)


def brute_force_topk(xb: np.ndarray, xq: np.ndarray, k: int) -> np.ndarray:
    gt = []
    for q in xq:
        sims = xb @ q
        gt.append(np.argpartition(-sims, k)[:k])
    return np.asarray(gt)


def run(xb, xq, k: int, M: int, ef_construction: int, ef: int):
    n, dim = xb.shape
    index = hnswlib.Index(space="ip", dim=dim)
    t0 = time.perf_counter()
    index.init_index(max_elements=n, ef_construction=ef_construction, M=M)
    index.add_items(xb)
    build_s = time.perf_counter() - t0
    index.set_ef(ef)

    lat = []
    for q in xq:
        t0 = time.perf_counter()
        index.knn_query(q, k=k)
        lat.append(time.perf_counter() - t0)
    lat = np.asarray(lat)
    labels, _ = index.knn_query(xq, k=k)
    gt = brute_force_topk(xb, xq, k)
    recall = float(
        np.mean([len(set(labels[i]) & set(gt[i])) / k for i in range(len(xq))])
    )
    return {
        "build_seconds": round(build_s, 4),
        "latency_ms_mean": round(float(lat.mean() * 1000), 4),
        "latency_ms_p95": round(float(np.percentile(lat, 95) * 1000), 4),
        "qps": round(float(1.0 / lat.mean()), 2),
        "recall_at_k": round(recall, 4),
        "k": k,
        "M": M,
        "ef_construction": ef_construction,
        "ef": ef,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--encoder", default="tfidf", choices=["tfidf", "dense"])
    p.add_argument("--n-base", type=int, default=2000)
    p.add_argument("--n-queries", type=int, default=50)
    p.add_argument("--dim", type=int, default=512)
    p.add_argument("--k", type=int, default=10)
    p.add_argument("--M", type=int, default=16)
    p.add_argument("--ef-construction", type=int, default=200)
    p.add_argument("--ef", type=int, default=200)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--tag", default="main")
    p.add_argument("--out", default="")
    args = p.parse_args()

    xb, xq, meta = load_embeddings(
        encoder=args.encoder,
        n_base=args.n_base,
        n_queries=args.n_queries,
        dim=args.dim,
        seed=args.seed,
    )
    metrics = run(xb, xq, args.k, args.M, args.ef_construction, args.ef)
    result = {**meta, "route": "plaintext-hnsw", "tag": args.tag, **metrics}
    out = Path(args.out) if args.out else RESULTS / f"hnsw_{args.tag}.json"
    out.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

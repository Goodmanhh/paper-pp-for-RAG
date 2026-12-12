#!/usr/bin/env python3
"""CKKS encrypted-query inner-product search on real embeddings (full scan)."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import tenseal as ts

from data_real import load_embeddings

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)


def make_context(poly_modulus_degree: int) -> tuple[ts.Context, int]:
    # 4096 often hits scale-out-of-bounds on long dots; clamp to >=8192.
    poly = max(int(poly_modulus_degree), 8192)
    bits = [60, 40, 40, 60]
    if poly >= 16384:
        bits = [60, 40, 40, 40, 60]
    context = ts.context(
        ts.SCHEME_TYPE.CKKS,
        poly_modulus_degree=poly,
        coeff_mod_bit_sizes=bits,
    )
    context.generate_galois_keys()
    context.global_scale = 2**40
    return context, poly


def run(xb, xq, k: int, poly_modulus_degree: int):
    n, dim = xb.shape
    context, poly = make_context(poly_modulus_degree)
    slots = poly // 2
    if dim > slots:
        xb = xb[:, :slots]
        xq = xq[:, :slots]

    lat, recalls, q_bytes, r_bytes = [], [], [], []
    t_enc, t_server, t_dec = [], [], []
    for q in xq:
        t0 = time.perf_counter()
        enc_q = ts.ckks_vector(context, q.tolist())
        t1 = time.perf_counter()
        q_bytes.append(len(enc_q.serialize()))
        scores_enc = [enc_q.dot(xb[j].tolist()) for j in range(n)]
        # count response bytes without attributing serialize cost to server compute
        resp = sum(len(s.serialize()) for s in scores_enc)
        t2 = time.perf_counter()
        r_bytes.append(resp)
        scores = np.array([s.decrypt()[0] for s in scores_enc], dtype=np.float64)
        t3 = time.perf_counter()
        t_enc.append(t1 - t0)
        t_server.append(t2 - t1)
        t_dec.append(t3 - t2)
        lat.append(t3 - t0)
        kk = min(k, n)
        topk = np.argpartition(-scores, kk - 1)[:kk]
        gt = np.argpartition(-(xb @ q), kk - 1)[:kk]
        recalls.append(len(set(topk.tolist()) & set(gt.tolist())) / k)
    return {
        "latency_s_mean": round(float(np.mean(lat)), 4),
        "latency_s_p95": round(float(np.percentile(lat, 95)), 4),
        "client_encrypt_s_mean": round(float(np.mean(t_enc)), 4),
        "server_compute_s_mean": round(float(np.mean(t_server)), 4),
        "client_decrypt_s_mean": round(float(np.mean(t_dec)), 4),
        "qps": round(float(1.0 / np.mean(lat)), 6),
        "recall_at_k": round(float(np.mean(recalls)), 4),
        "k": k,
        "query_ciphertext_kb": round(float(np.mean(q_bytes)) / 1024, 2),
        "response_ciphertext_mb": round(float(np.mean(r_bytes)) / 1e6, 2),
        "poly_modulus_degree": poly,
        "poly_requested": poly_modulus_degree,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--encoder", default="tfidf", choices=["tfidf", "dense"])
    p.add_argument("--n-base", type=int, default=300)
    p.add_argument("--n-queries", type=int, default=5)
    p.add_argument("--dim", type=int, default=512)
    p.add_argument("--k", type=int, default=10)
    p.add_argument("--poly-modulus-degree", type=int, default=8192)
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
    metrics = run(xb, xq, args.k, args.poly_modulus_degree)
    result = {
        **meta,
        "route": "ckks-inner-product",
        "tag": args.tag,
        **metrics,
        "note": "Full-scan CKKS; n_base kept modest for CPU cost",
    }
    out = Path(args.out) if args.out else RESULTS / f"ckks_{args.tag}.json"
    out.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

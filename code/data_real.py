#!/usr/bin/env python3
"""Real-text embeddings for RAG-style retrieval experiments.

Primary: 20 Newsgroups + TF-IDF (always via scikit-learn).
Optional: sentence-transformers dense vectors when the model downloads.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "results" / "_cache"
CACHE.mkdir(parents=True, exist_ok=True)


def _l2norm(x: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(x, axis=1, keepdims=True)
    n = np.maximum(n, 1e-12)
    return x / n


def _docs(seed: int = 42) -> list[str]:
    data = fetch_20newsgroups(
        subset="all",
        remove=("headers", "footers", "quotes"),
        shuffle=True,
        random_state=seed,
    )
    return list(data.data)


def load_20ng_tfidf(
    n_base: int = 2000,
    n_queries: int = 50,
    max_features: int = 512,
    seed: int = 42,
):
    docs = _docs(seed)
    if len(docs) < n_base + n_queries:
        raise RuntimeError(f"Not enough documents: {len(docs)}")
    train_docs, query_docs = train_test_split(
        docs, test_size=n_queries, random_state=seed
    )
    train_docs = train_docs[:n_base]
    vectorizer = TfidfVectorizer(max_features=max_features, stop_words="english")
    xb = vectorizer.fit_transform(train_docs).astype(np.float32).toarray()
    xq = vectorizer.transform(query_docs).astype(np.float32).toarray()
    xb, xq = _l2norm(xb), _l2norm(xq)
    meta = {
        "dataset": "20newsgroups",
        "encoder": "tfidf",
        "n_base": int(xb.shape[0]),
        "n_queries": int(xq.shape[0]),
        "dim": int(xb.shape[1]),
        "max_features": max_features,
        "seed": seed,
    }
    return xb, xq, meta


def load_20ng_dense(
    n_base: int = 2000,
    n_queries: int = 50,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    seed: int = 42,
):
    from sentence_transformers import SentenceTransformer

    safe = model_name.replace("/", "_")
    cache_path = CACHE / f"dense_{safe}_nb{n_base}_nq{n_queries}_s{seed}.npz"
    if cache_path.exists():
        data = np.load(cache_path, allow_pickle=True)
        xb = data["xb"]
        xq = data["xq"]
        raw = data["meta"]
        meta_s = raw.item() if hasattr(raw, "item") else str(raw)
        meta = json.loads(meta_s)
        meta["cached"] = True
        return xb, xq, meta

    docs = _docs(seed)
    if len(docs) < n_base + n_queries:
        raise RuntimeError(f"Not enough documents: {len(docs)}")
    train_docs, query_docs = train_test_split(
        docs, test_size=n_queries, random_state=seed
    )
    train_docs = train_docs[:n_base]
    model = SentenceTransformer(model_name)
    xb = model.encode(train_docs, show_progress_bar=False, convert_to_numpy=True)
    xq = model.encode(query_docs, show_progress_bar=False, convert_to_numpy=True)
    xb = _l2norm(xb.astype(np.float32))
    xq = _l2norm(xq.astype(np.float32))
    meta = {
        "dataset": "20newsgroups",
        "encoder": "sentence-transformers",
        "model": model_name,
        "n_base": int(xb.shape[0]),
        "n_queries": int(xq.shape[0]),
        "dim": int(xb.shape[1]),
        "seed": seed,
        "cached": False,
    }
    np.savez_compressed(cache_path, xb=xb, xq=xq, meta=np.array(json.dumps(meta)))
    return xb, xq, meta


def load_embeddings(
    encoder: str = "tfidf",
    n_base: int = 2000,
    n_queries: int = 50,
    dim: int = 512,
    seed: int = 42,
):
    if encoder == "dense":
        try:
            return load_20ng_dense(n_base=n_base, n_queries=n_queries, seed=seed)
        except Exception as e:  # noqa: BLE001
            print(f"[warn] dense encoder unavailable ({e}); falling back to tfidf")
            return load_20ng_tfidf(
                n_base=n_base, n_queries=n_queries, max_features=dim, seed=seed
            )
    return load_20ng_tfidf(
        n_base=n_base, n_queries=n_queries, max_features=dim, seed=seed
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--encoder", default="tfidf", choices=["tfidf", "dense"])
    p.add_argument("--n-base", type=int, default=200)
    p.add_argument("--n-queries", type=int, default=10)
    p.add_argument("--dim", type=int, default=512)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    xb, xq, meta = load_embeddings(
        encoder=args.encoder,
        n_base=args.n_base,
        n_queries=args.n_queries,
        dim=args.dim,
        seed=args.seed,
    )
    print(json.dumps(meta, indent=2))
    print("shapes", xb.shape, xq.shape)


if __name__ == "__main__":
    main()

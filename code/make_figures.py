#!/usr/bin/env python3
"""Generate multi-dimensional figures from results/*.json (no fabricated numbers)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

RESULTS = Path(__file__).resolve().parents[1] / "results"
FIG = Path(__file__).resolve().parents[1] / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 9,
    "axes.labelsize": 9,
    "legend.fontsize": 8,
    "figure.dpi": 150,
    "savefig.bbox": "tight",
    "axes.grid": True,
    "grid.alpha": 0.3,
})


def save(fig, name: str):
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    print("wrote", name)


def fig1_scaling():
    sc = json.loads((RESULTS / "scaling_hnsw_ckks.json").read_text())
    rows = [r for r in sc if "ckks_latency_s_mean" in r]
    n = [r["n_base"] for r in rows]
    h = [r["hnsw_latency_ms_mean"] for r in rows]
    c = [r["ckks_latency_s_mean"] for r in rows]
    mb = [r["ckks_response_ciphertext_mb"] for r in rows]

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    ax = axes[0]
    ax.plot(n, c, "o-", color="#c44e52", label="CKKS E2E (s)")
    ax.set_xlabel("Database size $n$")
    ax.set_ylabel("CKKS latency (s)")
    ax2 = ax.twinx()
    ax2.plot(n, h, "s--", color="#4c72b0", label="HNSW (ms)")
    ax2.set_ylabel("HNSW latency (ms)")
    lines1, lab1 = ax.get_legend_handles_labels()
    lines2, lab2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, lab1 + lab2, loc="upper left")
    ax.set_title("(a) Latency vs $n$")

    ax = axes[1]
    ax.plot(n, mb, "D-", color="#55a868")
    ax.set_xlabel("Database size $n$")
    ax.set_ylabel("CKKS response size (MB)")
    ax.set_title("(b) Communication vs $n$")
    fig.tight_layout()
    save(fig, "fig_scaling")


def fig2_ef_sweep():
    ef = json.loads((RESULTS / "hnsw_ef_sweep.json").read_text())
    xs = [r["ef"] for r in ef]
    lat = [r["latency_ms_mean"] for r in ef]
    rec = [r["recall_at_k"] for r in ef]
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    ax.plot(xs, lat, "o-", color="#4c72b0", label="Latency (ms)")
    ax.set_xlabel("HNSW ef")
    ax.set_ylabel("Latency (ms)")
    ax2 = ax.twinx()
    ax2.plot(xs, rec, "s--", color="#dd8452", label="Recall@10")
    ax2.set_ylabel("Recall@10")
    ax2.set_ylim(0.95, 1.005)
    lines1, lab1 = ax.get_legend_handles_labels()
    lines2, lab2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, lab1 + lab2, loc="center right")
    ax.set_title("HNSW ef sweep ($n$=5000)")
    fig.tight_layout()
    save(fig, "fig_hnsw_ef")


def fig3_poly_sweep():
    """N=16384 overhead vs N=8192 (ratios, not absolute curves — avoids dup with fig_scaling)."""
    rows = json.loads((RESULTS / "ckks_poly_n_sweep.json").read_text())
    ns = sorted({r["n_base"] for r in rows})

    def val(n, poly, key):
        return next(r[key] for r in rows if r["n_base"] == n and r["poly_modulus_degree"] == poly)

    lat_ratio = [val(n, 16384, "latency_s_mean") / val(n, 8192, "latency_s_mean") for n in ns]
    resp_ratio = [
        val(n, 16384, "response_ciphertext_mb") / val(n, 8192, "response_ciphertext_mb") for n in ns
    ]
    q_ratio = [
        val(n, 16384, "query_ciphertext_kb") / val(n, 8192, "query_ciphertext_kb") for n in ns
    ]

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    ax = axes[0]
    ax.plot(ns, lat_ratio, "o-", color="#c44e52", label="Latency ratio")
    ax.plot(ns, resp_ratio, "s--", color="#55a868", label="Response-size ratio")
    ax.axhline(2.0, color="gray", lw=0.8, ls=":", label="×2 reference")
    ax.set_xlabel("Database size $n$")
    ax.set_ylabel("Cost ratio ($N{=}16384$ / $N{=}8192$)")
    ax.set_ylim(0, max(lat_ratio + resp_ratio) * 1.15)
    ax.legend()
    ax.set_title("(a) Runtime / response overhead of larger $N$")

    ax = axes[1]
    x = np.arange(len(ns))
    w = 0.35
    ax.bar(x - w / 2, [val(n, 8192, "query_ciphertext_kb") for n in ns], w, label="$N$=8192", color="#4c72b0")
    ax.bar(x + w / 2, [val(n, 16384, "query_ciphertext_kb") for n in ns], w, label="$N$=16384", color="#c44e52")
    ax.set_xticks(x)
    ax.set_xticklabels([str(n) for n in ns])
    ax.set_xlabel("Database size $n$")
    ax.set_ylabel("Query ciphertext (KB)")
    ax.legend()
    ax.set_title("(b) Query size depends on $N$, not $n$")
    # annotate mean ratio
    ax.text(0.98, 0.92, f"mean $q$ ratio≈{np.mean(q_ratio):.2f}", transform=ax.transAxes, ha="right", fontsize=8)
    fig.tight_layout()
    save(fig, "fig_ckks_poly")


def fig4_main_multidim():
    h = json.loads((RESULTS / "hnsw_main.json").read_text())
    c = json.loads((RESULTS / "ckks_main.json").read_text())
    l = json.loads((RESULTS / "lwe_pir_main.json").read_text())
    hm = json.loads((RESULTS / "hnsw_matched_n2000.json").read_text())

    # Convert to comparable log latency in ms
    routes = ["HNSW\n(n=5000)", "HNSW\n(n=2000)", "LWE-PIR\n(n=5000)", "CKKS\n(n=2000)"]
    lat_ms = [
        h["latency_ms_mean"],
        hm["latency_ms_mean"],
        l["server_compute_ms_mean"],
        c["latency_s_mean"] * 1000,
    ]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    ax = axes[0]
    colors = ["#4c72b0", "#4c72b0", "#8172b3", "#c44e52"]
    ax.bar(routes, lat_ms, color=colors)
    ax.set_yscale("log")
    ax.set_ylabel("Latency (ms, log)")
    ax.set_title("(a) Latency (log scale)")

    ax = axes[1]
    # bandwidth: HNSW ~0, LWE query MB, CKKS response MB
    names = ["HNSW", "LWE-PIR\nquery", "CKKS\nresponse"]
    bw = [0.0, l["query_bytes_mean"] / 1e6, c["response_ciphertext_mb"]]
    ax.bar(names, bw, color=["#4c72b0", "#8172b3", "#c44e52"])
    ax.set_ylabel("Size (MB)")
    ax.set_title("(b) Communication footprint")
    fig.tight_layout()
    save(fig, "fig_main_multidim")


def fig5_quality():
    h = json.loads((RESULTS / "hnsw_main.json").read_text())
    c = json.loads((RESULTS / "ckks_main.json").read_text())
    l = json.loads((RESULTS / "lwe_pir_main.json").read_text())
    fig, ax = plt.subplots(figsize=(3.6, 2.6))
    ax.bar(
        ["HNSW\nRecall@10", "CKKS\nRecall@10", "LWE-PIR\nL2 err×10$^3$"],
        [h["recall_at_k"], c["recall_at_k"], l["retrieval_error_l2"] * 1000],
        color=["#4c72b0", "#c44e52", "#8172b3"],
    )
    ax.set_ylabel("Metric value")
    ax.set_title("Quality metrics (as reported)")
    ax.set_ylim(0, 1.15)
    fig.tight_layout()
    save(fig, "fig_quality")


def fig6_routes_schematic():
    """Simple schematic (figurespec-style) of three routes."""
    fig, ax = plt.subplots(figsize=(7.0, 2.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    boxes = [
        (0.4, 1.0, 2.8, 1.4, "Plaintext HNSW", "ANN + fast\nquery exposed", "#4c72b0"),
        (3.6, 1.0, 2.8, 1.4, "CKKS similarity", "Encrypted query\nfull-scan dots", "#c44e52"),
        (6.8, 1.0, 2.8, 1.4, "LWE-PIR", "Exact index only\nno ANN", "#8172b3"),
    ]
    for x, y, w, h, title, body, color in boxes:
        rect = plt.Rectangle((x, y), w, h, fill=True, facecolor=color, alpha=0.15, edgecolor=color, lw=1.5)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.35, title, ha="center", va="top", fontsize=9, fontweight="bold", color=color)
        ax.text(x + w / 2, y + 0.45, body, ha="center", va="center", fontsize=8)
    ax.text(5, 0.35, "Same 20 Newsgroups + MiniLM embeddings; measure latency / recall / bandwidth", ha="center", fontsize=8)
    ax.set_title("Three evaluation routes for privacy-preserving vector retrieval", fontsize=10)
    fig.tight_layout()
    save(fig, "fig_routes")


def fig7_ckks_breakdown():
    d = json.loads((RESULTS / "ckks_main.json").read_text())
    labels = ["Encrypt\n(client)", "Server\ncompute", "Decrypt\n(client)"]
    vals = [
        d["client_encrypt_s_mean"],
        d["server_compute_s_mean"],
        d["client_decrypt_s_mean"],
    ]
    colors = ["#4c72b0", "#c44e52", "#8172b3"]
    fig, ax = plt.subplots(figsize=(3.6, 2.6))
    ax.bar(labels, vals, color=colors)
    ax.set_ylabel("Time (s)")
    ax.set_title(f"CKKS timing breakdown ($n$={d['n_base']})")
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:.3f}s", ha="center", va="bottom", fontsize=7)
    fig.tight_layout()
    save(fig, "fig_ckks_breakdown")


def fig8_multiseed():
    h = json.loads((RESULTS / "hnsw_multiseed.json").read_text())
    c = json.loads((RESULTS / "ckks_multiseed.json").read_text())
    l = json.loads((RESULTS / "lwe_pir_multiseed.json").read_text())
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))

    ax = axes[0]
    # latency: HNSW ms, LWE ms, CKKS s -> plot as log ms
    means = [
        h["latency_ms_mean_mean"],
        l["server_compute_ms_mean_mean"],
        c["latency_s_mean_mean"] * 1000,
    ]
    stds = [
        h["latency_ms_mean_std"],
        l["server_compute_ms_mean_std"],
        c["latency_s_mean_std"] * 1000,
    ]
    names = ["HNSW\n(ms)", "LWE-PIR\nserver (ms)", "CKKS E2E\n(ms)"]
    ax.bar(names, means, yerr=stds, capsize=3, color=["#4c72b0", "#8172b3", "#c44e52"], ecolor="black")
    ax.set_yscale("log")
    ax.set_ylabel("Latency (log ms)")
    ax.set_title("(a) Multi-seed latency (mean±std, 3 seeds)")

    ax = axes[1]
    ax.bar(
        ["HNSW\nR@10", "CKKS\nR@10", "LWE\nL2×10$^3$"],
        [h["recall_at_k_mean"], c["recall_at_k_mean"], l["retrieval_error_l2_mean"] * 1000],
        yerr=[h["recall_at_k_std"], c["recall_at_k_std"], l["retrieval_error_l2_std"] * 1000],
        capsize=3,
        color=["#4c72b0", "#c44e52", "#8172b3"],
        ecolor="black",
    )
    ax.set_ylabel("Metric")
    ax.set_title("(b) Multi-seed quality (mean±std)")
    ax.set_ylim(0, 1.15)
    fig.tight_layout()
    save(fig, "fig_multiseed")


if __name__ == "__main__":
    fig1_scaling()
    fig2_ef_sweep()
    fig3_poly_sweep()
    fig4_main_multidim()
    fig5_quality()
    fig6_routes_schematic()
    fig7_ckks_breakdown()
    fig8_multiseed()
    print("done", FIG)

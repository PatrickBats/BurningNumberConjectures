#!/usr/bin/env python3
"""Combined sweep across the full 1,588-graph corpus and the canonical
Section 5 figure of the note.

Sources:
  1. ``data/broader_paper_results.csv`` --- the broader paper's 137
     training and stress-test graphs (already-computed b, gamma).
  2. ``results/ceiling_trees/all_trees.csv`` --- the 399-tree tree sweep
     (already-computed b, gamma).
  3. ``nx.graph_atlas_g()`` --- every connected graph on n <= 7
     (995 graphs; b and gamma computed live).
  4. Larger random labelled trees (n in {30, 40, 50, 60}) --- live.
  5. Generalised stretched caterpillars SC(k, m) for m = 4..10,
     k = 1..3 --- live.
  6. Mycielski graphs M_2..M_5 --- live.

Outputs:
  - ``results/all_graphs/all_graphs.csv`` (1,588 rows)
  - ``results/all_graphs/scatter.png`` (Figure 2 of the note)

Usage
-----
$ python scripts/run_all_graphs.py
"""

from __future__ import annotations

import math
import random
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd

from burning_number_conjectures import (
    burning_number,
    domination_number,
    stretched_caterpillar_general,
)


REPO_ROOT = Path(__file__).resolve().parent.parent


def main():
    rows = []  # (name, family, n, b, gamma)

    # 1. Broader paper data (already computed, just load)
    broader = pd.read_csv(REPO_ROOT / "data" / "broader_paper_results.csv")
    for _, r in broader.iterrows():
        rows.append((r["name"], r["family"], int(r["order"]),
                     int(r["burning_number"]), int(r["domination_number"])))
    print(f"  broader paper: {len(broader)} graphs")

    # 2. Extended trees corpus (already computed, just load if available)
    trees_csv = REPO_ROOT / "results" / "ceiling_trees" / "all_trees.csv"
    if trees_csv.exists():
        trees = pd.read_csv(trees_csv)
        for _, r in trees.iterrows():
            rows.append((r["name"], "trees_extended", int(r["n"]),
                         int(r["b"]), int(r["gamma"])))
        print(f"  + trees_extended: {len(trees)} (loaded)")
    else:
        print(f"  - trees_extended: missing; run scripts/run_ceiling_trees.py first")
        print(f"    (proceeding without trees_extended)")

    # 3..6. Compute the rest live
    print(f"  computing live categories (atlas + new families)...")
    t0 = time.time()

    def add(G, name, family):
        if G.number_of_nodes() < 2 or not nx.is_connected(G):
            return
        b = burning_number(G)
        gamma = domination_number(G)
        rows.append((name, family, G.number_of_nodes(), b, gamma))

    for i, G in enumerate(nx.graph_atlas_g()):
        add(G, f"Atlas#{i}", "atlas")
    print(f"    atlas done ({time.time() - t0:.1f}s)")

    rng = random.Random(2026)
    rand_tree_fn = getattr(nx, "random_labeled_tree", None) or nx.random_tree
    for n in (30, 40, 50, 60):
        for trial in range(8):
            T = rand_tree_fn(n, seed=rng.randint(0, 10**9))
            add(T, f"RandTree(n={n},#{trial})", "random_large")
    print(f"    random_large done ({time.time() - t0:.1f}s)")

    for m in range(4, 11):
        for k in (1, 2, 3):
            add(stretched_caterpillar_general(m, k),
                f"SC({k},{m})", "stretched_general")
    print(f"    SC(k,m) done ({time.time() - t0:.1f}s)")

    if hasattr(nx, "mycielskian"):
        G = nx.complete_graph(2)
        for level in range(2, 6):
            add(G, f"Mycielski_M{level}", "mycielski")
            if level < 5:
                G = nx.mycielskian(G)
    print(f"    mycielski done ({time.time() - t0:.1f}s)")

    df = pd.DataFrame(rows, columns=["name", "family", "order",
                                     "burning_number", "domination_number"])
    df["bound"] = df["domination_number"].apply(lambda g: math.ceil(g / 2) + 2)
    df["slack"] = df["bound"] - df["burning_number"]

    print()
    print(f"Total graphs:    {len(df)}")
    print(f"Counterexamples: {(df['slack'] < 0).sum()}")
    print(f"Slack distribution: {dict(sorted(df['slack'].value_counts().items()))}")
    print(f"Tight (slack=0): {(df['slack'] == 0).sum()}")

    # ── Figure 2 ──────────────────────────────────────────────────────────────
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Computer Modern Roman", "Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "cm",
        "font.size": 11,
        "axes.linewidth": 0.8,
        "axes.edgecolor": "black",
        "axes.labelcolor": "black",
        "xtick.color": "black",
        "ytick.color": "black",
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.size": 4,
        "ytick.major.size": 4,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
    })
    fig, ax = plt.subplots(figsize=(7.0, 6.5), facecolor="white")
    ax.set_facecolor("white")

    counts = df.groupby(["bound", "burning_number"]).size().reset_index(name="count")

    pad = 0.7
    lo = min(df["bound"].min(), df["burning_number"].min()) - pad
    hi = max(df["bound"].max(), df["burning_number"].max()) + pad

    ax.fill_between([lo, hi], [lo, hi], [hi + 5, hi + 5],
                    color="0.92", zorder=0, linewidth=0)
    ax.plot([lo, hi], [lo, hi], color="black", linewidth=0.9,
            linestyle="--", zorder=2, dashes=(4, 3))

    areas = 60 + np.sqrt(counts["count"]) * 28
    ax.scatter(counts["bound"], counts["burning_number"],
               s=areas,
               facecolor="#274b6d", edgecolor="black",
               linewidths=0.7, alpha=0.85, zorder=4)

    for _, r in counts.iterrows():
        c = int(r["count"])
        ax.annotate(str(c),
                    xy=(r["bound"], r["burning_number"]),
                    ha="center", va="center",
                    fontsize=8 if c < 100 else (9 if c < 1000 else 10),
                    color="white", zorder=5)

    ax.set_xlabel(r"$\left\lceil \gamma(G)/2 \right\rceil + 2$",
                  fontsize=13, labelpad=8)
    ax.set_ylabel(r"$b(G)$", fontsize=13, labelpad=8)

    fig.suptitle(
        r"Verification of $b(G)\,\leq\,\lceil \gamma(G)/2 \rceil + 2$",
        fontsize=13, y=0.97)
    n_total = len(df)
    n_tight = int((df["slack"] == 0).sum())
    n_ce = int((df["slack"] < 0).sum())
    status = "no counterexample" if n_ce == 0 else f"{n_ce} counterexamples"
    ax.set_title(
        f"{n_total} graphs across {df['family'].nunique()} families --- "
        f"{status}; {n_tight} achieve equality",
        fontsize=10, color="#444444", pad=8)

    ax.text(hi - 0.5, hi - 0.5, r"$b = \lceil \gamma/2 \rceil + 2$",
            fontsize=10, ha="right", va="top",
            rotation=45, rotation_mode="anchor", color="0.3")

    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    xtmin, xtmax = int(np.ceil(lo)), int(np.floor(hi))
    ax.set_xticks(range(xtmin, xtmax + 1))
    ax.set_yticks(range(xtmin, xtmax + 1))
    ax.set_aspect("equal")
    ax.grid(False)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(True)
        ax.spines[spine].set_linewidth(0.8)
    plt.tight_layout()

    out_dir = REPO_ROOT / "results" / "all_graphs"
    out_dir.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_dir / "scatter.png", dpi=200, bbox_inches="tight")
    df.to_csv(out_dir / "all_graphs.csv", index=False)
    print(f"\nSaved: {out_dir / 'scatter.png'}")
    print(f"Saved: {out_dir / 'all_graphs.csv'}  ({len(df)} rows)")


if __name__ == "__main__":
    main()

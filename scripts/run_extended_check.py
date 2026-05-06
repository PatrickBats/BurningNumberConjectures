#!/usr/bin/env python3
"""Extended verification beyond trees: the connected-graph atlas for
n <= 7, larger random trees (n in {30, 40, 50, 60}), the generalised
SC(k, m) family, and Mycielski graphs.

Reports any counterexamples; does not produce the figure (use
``run_all_graphs.py`` for the canonical Section 5 figure).

Usage
-----
$ python scripts/run_extended_check.py
"""

from __future__ import annotations

import math
import random
import time
from collections import Counter
from pathlib import Path

import networkx as nx
import pandas as pd

from burning_number_conjectures import (
    burning_number,
    domination_number,
    stretched_caterpillar_general,
)


def main():
    rows = []
    counterexamples = []
    t0 = time.time()

    def add(G, name, family):
        if G.number_of_nodes() < 2 or not nx.is_connected(G):
            return
        b = burning_number(G)
        gamma = domination_number(G)
        bound = math.ceil(gamma / 2) + 2
        slack = bound - b
        rec = (name, family, G.number_of_nodes(), b, gamma, bound, slack)
        rows.append(rec)
        if slack < 0:
            counterexamples.append(rec)
            print(f"  !!! COUNTEREXAMPLE: {rec}")

    # 1. Connected graph atlas for n <= 7 (exhaustive)
    print("=== 1. Atlas (connected, n <= 7) ===")
    for i, G in enumerate(nx.graph_atlas_g()):
        add(G, f"Atlas#{i}", "atlas")
    print(f"  done ({time.time() - t0:.1f}s)")

    # 2. Larger random trees
    print("=== 2. Larger random trees (n = 30..60) ===")
    rng = random.Random(2026)
    rand_tree_fn = getattr(nx, "random_labeled_tree", None) or nx.random_tree
    for n in (30, 40, 50, 60):
        for trial in range(8):
            T = rand_tree_fn(n, seed=rng.randint(0, 10**9))
            add(T, f"RandTree(n={n},#{trial})", "random_large")
    print(f"  done ({time.time() - t0:.1f}s)")

    # 3. Generalised SC(k, m) family
    print("=== 3. SC(k, m) for m = 4..10, k = 1..3 ===")
    for m in range(4, 11):
        for k in (1, 2, 3):
            add(stretched_caterpillar_general(m, k),
                f"SC({k},{m})", "stretched_general")
    print(f"  done ({time.time() - t0:.1f}s)")

    # 4. Mycielski graphs (M_2..M_5)
    print("=== 4. Mycielski graphs ===")
    if hasattr(nx, "mycielskian"):
        G = nx.complete_graph(2)
        for level in range(2, 6):
            add(G, f"Mycielski_M{level}", "mycielski")
            if level < 5:
                G = nx.mycielskian(G)
    else:
        print("  (skipped: nx.mycielskian unavailable)")
    print(f"  done ({time.time() - t0:.1f}s)")

    print()
    print(f"Total new graphs: {len(rows)}")
    print(f"Counterexamples:  {len(counterexamples)}")

    df = pd.DataFrame(rows, columns=["name", "family", "n", "b", "gamma", "bound", "slack"])
    by_fam = Counter(df["family"])
    print()
    print("By family:")
    for fam, cnt in sorted(by_fam.items()):
        sub = df[df["family"] == fam]
        print(f"  {fam:22s} n={cnt:4d}  max_gamma={sub['gamma'].max():3d}"
              f"  max_b={sub['b'].max():3d}  tight={(sub['slack']==0).sum()}")

    out_dir = Path(__file__).resolve().parent.parent / "results" / "extended_check"
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / "extended.csv", index=False)
    print(f"\nSaved: {out_dir / 'extended.csv'}  ({len(df)} rows)")


if __name__ == "__main__":
    main()

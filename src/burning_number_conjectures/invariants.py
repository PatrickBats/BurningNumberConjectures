"""Thin wrappers around graphcalc's burning number, domination number,
and Havel--Hakimi residue, with a fallback for the residue in case the
installed graphcalc version lacks it.

The note pins ``graphcalc<2.0`` (the 1.x line exposes these at the top
level). On graphcalc 2.x the same functions live in
``graphcalc.graphs.invariants``; we don't currently support that build
path because version 2 broke the public API.
"""

from __future__ import annotations

import networkx as nx
import graphcalc as _gc


def burning_number(G: nx.Graph) -> int:
    """Burning number b(G) of a connected graph.

    Forwards to :func:`graphcalc.burning_number`. For trees this matches
    the BJR bound b(T) <= ceil(sqrt(n)).
    """
    return int(_gc.burning_number(G))


def domination_number(G: nx.Graph) -> int:
    """Domination number gamma(G)."""
    return int(_gc.domination_number(G))


def _havel_hakimi_residue_fallback(G: nx.Graph) -> int:
    """Pure-Python fallback Havel--Hakimi residue, used if graphcalc does
    not expose ``havel_hakimi_residue``. Returns the number of zeros
    remaining after iterative Havel--Hakimi reduction.
    """
    seq = sorted([d for _, d in G.degree()], reverse=True)
    while seq and seq[0] > 0:
        d = seq[0]
        seq = seq[1:]
        if d > len(seq):
            return 0
        for i in range(d):
            seq[i] -= 1
        seq.sort(reverse=True)
    return len(seq)


def havel_hakimi_residue(G: nx.Graph) -> int:
    """Havel--Hakimi residue HH(G).

    Uses :func:`graphcalc.havel_hakimi_residue` if available, falls back
    to a local implementation otherwise.
    """
    fn = getattr(_gc, "havel_hakimi_residue", None)
    if fn is not None:
        return int(fn(G))
    return _havel_hakimi_residue_fallback(G)

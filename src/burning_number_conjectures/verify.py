"""Single-graph verification of the ceiling conjecture
b(G) <= ceil(gamma(G) / 2) + 2.

Usage
-----
>>> import networkx as nx
>>> from burning_number_conjectures import check
>>> check(nx.path_graph(5))
{'n': 5, 'b': 3, 'gamma': 2, 'bound': 3, 'slack': 0}
"""

from __future__ import annotations

import math

import networkx as nx

from .invariants import burning_number, domination_number


def check(G: nx.Graph) -> dict:
    """Return ``{n, b, gamma, bound, slack}`` for the ceiling conjecture.

    ``slack`` is ``bound - b``: zero means the bound is tight, negative
    would mean a counterexample to Conjecture 15 of the note.

    Raises
    ------
    ValueError
        If ``G`` has fewer than two vertices or is not connected.
    """
    if G.number_of_nodes() < 2:
        raise ValueError("Burning number is defined for n >= 2.")
    if not nx.is_connected(G):
        raise ValueError("Burning number is defined for connected graphs.")

    n = G.number_of_nodes()
    b = burning_number(G)
    gamma = domination_number(G)
    bound = math.ceil(gamma / 2) + 2
    slack = bound - b
    return {"n": n, "b": b, "gamma": gamma, "bound": bound, "slack": slack}

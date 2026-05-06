"""burning_number_conjectures: code accompanying the note
*On the Burning Number and Classical Graph Parameters*
(Batsell, Chen, Santhanam, 2026).

Public API:
    check(G)                            -> dict with n, b, gamma, bound, slack
    stretched_caterpillar(k, m=3)       -> tree (the SC family from the paper)
    stretched_caterpillar_general(m, k) -> tree (the SC(k, m) generalisation)
    spider_graph, caterpillar_graph, lobster_graph,
    broom_graph, double_star_graph     -> standard tree constructors
    burning_number, domination_number  -> graphcalc wrappers
    havel_hakimi_residue                -> graphcalc wrapper with fallback
"""

from .graphs import (
    stretched_caterpillar,
    stretched_caterpillar_general,
    spider_graph,
    caterpillar_graph,
    lobster_graph,
    broom_graph,
    double_star_graph,
)
from .invariants import (
    burning_number,
    domination_number,
    havel_hakimi_residue,
)
from .verify import check

__all__ = [
    "check",
    "stretched_caterpillar",
    "stretched_caterpillar_general",
    "spider_graph",
    "caterpillar_graph",
    "lobster_graph",
    "broom_graph",
    "double_star_graph",
    "burning_number",
    "domination_number",
    "havel_hakimi_residue",
]

__version__ = "0.1.0"

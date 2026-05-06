"""Graph constructors used in the note.

The :func:`stretched_caterpillar` family is the central adversarial
example: SC_k disproves the original (continuous) trees-only conjecture
b(T) <= gamma(T)/2 + 2 (Section 4 of the note), and the generalised
SC(k, m) family supplies the new tight witnesses at gamma in {4, 5, 6, 8}
documented in Section 5.

Every function returns a :class:`networkx.Graph` with vertex labels
``0, 1, 2, ...`` (NetworkX integer labels).
"""

from __future__ import annotations

import networkx as nx


def stretched_caterpillar(k: int) -> nx.Graph:
    """The original SC_k from the note (Definition 12).

    Spine ``P_9`` on vertices ``v_0, v_1, ..., v_8`` with ``k`` pendant
    leaves attached to each of ``v_1, v_4, v_7``. Has gamma = 3 and
    b = 4 for every k >= 1, hence b > gamma/2 + 2 = 3.5 ---
    disproves Conjecture 6.

    Parameters
    ----------
    k : int
        Number of pendant leaves per anchor (k >= 1).

    Returns
    -------
    networkx.Graph
        Tree on 9 + 3k vertices.
    """
    if k < 1:
        raise ValueError("k must be >= 1")
    G = nx.path_graph(9)
    nid = 9
    for v in (1, 4, 7):
        for _ in range(k):
            G.add_edge(v, nid)
            nid += 1
    return G


def stretched_caterpillar_general(m: int, k: int) -> nx.Graph:
    """The generalised SC(k, m) family.

    Spine ``P_{3m}`` with ``k`` pendant leaves attached at vertices
    ``v_1, v_4, v_7, ..., v_{3m-2}`` (m anchors evenly spaced). The
    original :func:`stretched_caterpillar` is recovered as
    ``stretched_caterpillar_general(m=3, k=k)``.

    Has gamma = m and provides new tight witnesses for the ceiling
    conjecture at gamma in {4, 5, 6, 8} (Section 5 of the note).

    Parameters
    ----------
    m : int
        Number of anchors (m >= 1).
    k : int
        Pendants per anchor (k >= 1).
    """
    if m < 1 or k < 1:
        raise ValueError("m and k must be >= 1")
    G = nx.path_graph(3 * m)
    nid = 3 * m
    for j in range(m):
        anchor = 3 * j + 1
        for _ in range(k):
            G.add_edge(anchor, nid)
            nid += 1
    return G


def double_star_graph(a: int, b: int) -> nx.Graph:
    """Double star DS(a, b): two centres joined by an edge, with a leaves
    on one centre and b on the other.

    Vertex 0 has ``a`` pendant leaves; vertex 1 has ``b`` pendant leaves.
    Total order is ``a + b + 2``.
    """
    G = nx.Graph()
    G.add_edge(0, 1)
    for i in range(a):
        G.add_edge(0, 2 + i)
    for j in range(b):
        G.add_edge(1, 2 + a + j)
    return G


def broom_graph(path_len: int, brush_leaves: int) -> nx.Graph:
    """Broom: a path on ``path_len`` vertices with ``brush_leaves``
    pendant leaves attached at one endpoint.

    Total order is ``path_len + brush_leaves``.
    """
    G = nx.path_graph(path_len)
    endpoint = path_len - 1
    for i in range(brush_leaves):
        G.add_edge(endpoint, path_len + i)
    return G


def spider_graph(legs: int, length: int) -> nx.Graph:
    """Spider with ``legs`` legs, each of length ``length`` (so vertex 0
    is the centre and the spider has 1 + legs * length vertices).
    """
    G = nx.Graph()
    G.add_node(0)
    nid = 1
    for _ in range(legs):
        prev = 0
        for _ in range(length):
            G.add_edge(prev, nid)
            prev = nid
            nid += 1
    return G


def caterpillar_graph(spine_length: int, leaves_per_vertex: int) -> nx.Graph:
    """Caterpillar with a spine of ``spine_length`` vertices and
    ``leaves_per_vertex`` pendant leaves at each internal spine vertex.

    Internal vertices are ``v_1, ..., v_{spine_length - 2}``.
    """
    G = nx.path_graph(spine_length)
    nid = spine_length
    for v in range(1, spine_length - 1):
        for _ in range(leaves_per_vertex):
            G.add_edge(v, nid)
            nid += 1
    return G


def lobster_graph(spine_length: int, branch_count: int, twig_count: int) -> nx.Graph:
    """Lobster: a tree where pruning all leaves produces a caterpillar.

    Spine of ``spine_length`` vertices; each internal spine vertex gets
    ``branch_count`` branches, and each branch gets ``twig_count`` twigs.
    """
    G = nx.path_graph(spine_length)
    nid = spine_length
    for v in range(1, spine_length - 1):
        for _ in range(branch_count):
            branch = nid
            G.add_edge(v, branch)
            nid += 1
            for _ in range(twig_count):
                G.add_edge(branch, nid)
                nid += 1
    return G

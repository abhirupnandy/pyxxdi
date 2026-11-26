"""Numpy reimplementations of the two ``agop`` functions xxdi actually uses.

xxdi (R) depends on the ``agop`` package, but only calls ``agop::index.h`` and
``agop::index.g`` — plain Hirsch/Egghe indices over a numeric vector. These are
reimplemented here so the Python port has no R-interop dependency (see
CLAUDE.md, "Code standards").
"""

from __future__ import annotations

import numpy as np

__all__: list[str] = []


def _sorted_desc_nonnegative(x: np.ndarray) -> np.ndarray:
    if x.size == 0:
        raise ValueError("citation vector must not be empty")
    if np.any(x < 0):
        raise ValueError("citation values must be non-negative")
    return np.sort(x)[::-1]


def _count_leading_true(satisfied: np.ndarray, n: int) -> int:
    if satisfied.all():
        return n
    return int(np.argmax(~satisfied))


def _index_h(citations: np.ndarray) -> int:
    """Hirsch's h-index: ``max{i : x_(i) >= i}`` for ``x`` sorted descending.

    Mirrors ``agop::index_h`` (agop 0.2.4, ``R/src/agops_impact.cpp``).

    References
    ----------
    Hirsch, J.E. (2005), "An index to quantify individual's scientific
    research output", PNAS 102(46), 16569-16572.
    """
    x = _sorted_desc_nonnegative(np.asarray(citations, dtype=float))
    ranks = np.arange(1, x.size + 1)
    return _count_leading_true(x >= ranks, x.size)


def _index_g(citations: np.ndarray) -> int:
    """Egghe's g-index: ``max{i : sum(x_(1..i)) >= i**2}`` for ``x`` sorted descending.

    Mirrors ``agop::index_g`` (agop 0.2.4, ``R/src/agops_impact.cpp``).

    References
    ----------
    Egghe, L. (2006), "Theory and practise of the g-index",
    Scientometrics 69(1), 131-152.
    """
    x = _sorted_desc_nonnegative(np.asarray(citations, dtype=float))
    ranks = np.arange(1, x.size + 1)
    cumulative = np.cumsum(x)
    return _count_leading_true(cumulative >= ranks**2, x.size)

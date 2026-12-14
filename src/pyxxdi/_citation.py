"""Core citation indices: h_index and g_index.

Direct ports of xxdi (R)'s ``h_index``/``g_index``, which have no
bibliometric-category dependency (see ``R/h_index.R``, ``R/g_index.R``).
"""

from __future__ import annotations

import pandas as pd

from ._agop import _index_g, _index_h
from ._validate import (
    _citation_series,
    _id_series,
    _require_columns,
    _require_dataframe_shape,
)

__all__ = ["g_index", "h_index"]


def _prepare_citation_values(
    df: pd.DataFrame, cit: str, id: str | None, plot: bool
) -> pd.Series:
    _require_dataframe_shape(df)
    _require_columns(df, cit, id)
    cit_series = _citation_series(df, cit)
    if id is not None:
        _id_series(df, id)
        if plot:
            raise NotImplementedError(
                "plot=True is not implemented yet; plotting support is planned for a "
                "later phase (see docs/ROADMAP.md)"
            )

    valid = cit_series.dropna()
    if valid.empty:
        raise ValueError(
            "no citation values remain after dropping missing 'cit' entries"
        )
    return valid


def h_index(
    df: pd.DataFrame, cit: str, id: str | None = None, plot: bool = False
) -> int:
    """Hirsch's h-index for an institution's bibliometric data.

    Parameters
    ----------
    df : pandas.DataFrame
        Bibliometric data in edge-list form. Must have at least 2 rows and 1
        column. Each row represents a document.
    cit : str
        Name of the column in `df` holding citation counts (one non-negative
        integer per document; missing values are dropped before computing the
        index).
    id : str, optional
        Name of the column in `df` holding a unique identifier per document.
        Must contain no missing values when given. Only used so a future
        `plot=True` has something to label the x-axis with.
    plot : bool, default False
        Reserved for a later phase; must be False unless `id` is also given,
        and currently always raises `NotImplementedError` when True.

    Returns
    -------
    int
        The h-index value: the largest `i` such that at least `i` documents
        have each received at least `i` citations.

    References
    ----------
    Hirsch, J.E. (2005), "An index to quantify an individual's scientific
    research output", Proceedings of the National Academy of Sciences
    102(46), 16569-16572.
    """
    values = _prepare_citation_values(df, cit, id, plot)
    return _index_h(values.to_numpy(dtype=float))


def g_index(
    df: pd.DataFrame, cit: str, id: str | None = None, plot: bool = False
) -> int:
    """Egghe's g-index for an institution's bibliometric data.

    Parameters
    ----------
    df : pandas.DataFrame
        Bibliometric data in edge-list form. Must have at least 2 rows and 1
        column. Each row represents a document.
    cit : str
        Name of the column in `df` holding citation counts (one non-negative
        integer per document; missing values are dropped before computing the
        index).
    id : str, optional
        Name of the column in `df` holding a unique identifier per document.
        Must contain no missing values when given. Only used so a future
        `plot=True` has something to label the x-axis with.
    plot : bool, default False
        Reserved for a later phase; must be False unless `id` is also given,
        and currently always raises `NotImplementedError` when True.

    Returns
    -------
    int
        The g-index value: the largest `i` such that the top `i` documents,
        ranked by citations, have jointly received at least `i**2` citations.

    References
    ----------
    Egghe, L. (2006), "Theory and practise of the g-index", Scientometrics
    69(1), 131-152.
    """
    values = _prepare_citation_values(df, cit, id, plot)
    return _index_g(values.to_numpy(dtype=float))

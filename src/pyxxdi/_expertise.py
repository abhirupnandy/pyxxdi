"""Expertise indices based on keyword or category citation totals."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from ._agop import _index_g, _index_h
from ._validate import (
    _citation_series,
    _require_columns,
    _require_dataframe_shape,
)

__all__ = ["x_index"]


def _label_citations(
    df: pd.DataFrame,
    label: str,
    id: str,
    cit: str,
    dlm: str,
) -> pd.DataFrame:
    _require_dataframe_shape(df, min_cols=3)
    required = (label, id, cit)
    if any(not isinstance(name, str) for name in required):
        raise TypeError("column names must be strings")
    _require_columns(df, *required)
    separator = re.compile(dlm)

    rows = pd.DataFrame(
        {
            "label": df[label].astype("string"),
            "id": df[id],
            "cit": _citation_series(df, cit),
        }
    )
    rows = rows.dropna().drop(columns="id")
    labels = rows["label"].str.split(separator)
    if separator.groups:
        # Python's split includes captured delimiters. tidyr keeps only the fields.
        labels = labels.str[:: separator.groups + 1]
    rows = rows.assign(label=labels).explode("label")
    rows = rows.loc[rows["label"].notna() & rows["label"].ne("")]
    # xxdi discards empty fields before trimming whitespace.
    return rows.assign(label=rows["label"].str.strip(" \t\r\n"))


def _rank_labels(rows: pd.DataFrame, type: str, plot: bool) -> tuple[int, list[str]]:
    if type not in ("h", "g"):
        raise ValueError("type must be 'h' or 'g'")
    if not isinstance(plot, bool | np.bool_):
        raise TypeError("plot must be a boolean")
    if plot:
        raise NotImplementedError("plotting support is planned for a later phase")

    # Start in label order so ties keep the same order as in xxdi.
    totals = rows.groupby("label", sort=True)["cit"].sum()
    totals = totals.sort_values(ascending=False, kind="stable")
    index = _index_h if type == "h" else _index_g
    value = index(totals.to_numpy(dtype=float))
    return value, totals.index[:value].tolist()


def x_index(
    df: pd.DataFrame,
    kw: str,
    id: str,
    cit: str,
    type: str = "h",
    dlm: str = ";",
    plot: bool = False,
) -> dict[str, int | list[str]]:
    """Compute an institution's expertise index from keyword citation totals.

    Parameters
    ----------
    df : pandas.DataFrame
        Bibliometric data with at least two rows and three columns.
    kw : str
        Column containing one or more keywords per document.
    id : str
        Document identifier column. Rows with missing identifiers are dropped.
    cit : str
        Citation count column. Counts are coerced to non-negative integers.
        Rows with missing counts are dropped.
    type : {"h", "g"}, default "h"
        Rank rule applied to the keyword citation totals.
    dlm : str, default ";"
        Delimiter pattern for splitting keywords.
    plot : bool, default False
        Reserved for plotting support. True raises NotImplementedError.

    Returns
    -------
    dict
        ``value`` is the index and ``keywords`` is the list of core keywords
        ordered by descending citation total.

    References
    ----------
    Lathabai, H. H., Nandy, A., and Singh, V. K. (2021).
    Scientometrics 126, 9557–9583. doi:10.1007/s11192-021-04188-3.
    """
    rows = _label_citations(df, kw, id, cit, dlm)
    value, keywords = _rank_labels(rows, type, plot)
    return {"value": value, "keywords": keywords}

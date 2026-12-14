"""Expertise indices based on keyword or category citation totals."""

from __future__ import annotations

import re
from math import fsum

import numpy as np
import pandas as pd

from ._agop import _index_g, _index_h
from ._validate import (
    _as_nullable_integers,
    _citation_series,
    _require_columns,
    _require_dataframe_shape,
)

__all__ = ["x_index", "xd_index"]


def _label_citations(
    df: pd.DataFrame,
    label: str,
    id: str,
    cit: str,
    dlm: str,
    inst: str | None = None,
) -> pd.DataFrame:
    _require_dataframe_shape(df, min_cols=3)
    required = (label, id, cit) if inst is None else (label, id, cit, inst)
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
    if inst is not None:
        counts = _as_nullable_integers(df[inst])
        if (counts.dropna() < 1).any():
            raise ValueError(f"column '{inst}' must contain counts of at least 1")
        rows["inst"] = counts

    rows = rows.dropna().drop(columns="id")
    labels = rows["label"].str.split(separator)
    if separator.groups:
        # Python's split includes captured delimiters. tidyr keeps only the fields.
        labels = labels.str[:: separator.groups + 1]
    rows = rows.assign(label=labels).explode("label")
    rows = rows.loc[rows["label"].notna() & rows["label"].ne("")]
    # x_index discards empty fields before trimming. xd_index also checks afterwards.
    return rows.assign(label=rows["label"].str.strip(" \t\r\n"))


def _field_normalise(rows: pd.DataFrame, mfc: pd.DataFrame | None) -> pd.DataFrame:
    if mfc is None:
        means = rows.groupby("label")["cit"].transform("mean")
    else:
        rows = rows.merge(
            mfc[["cat", "mean"]].rename(columns={"cat": "label"}),
            on="label",
            how="left",
        ).dropna(subset=["mean"])
        means = rows["mean"]
    return rows.assign(cit=rows["cit"] / means.replace(0, 0.01))


def _validate_field_means(mfc: pd.DataFrame) -> None:
    if not isinstance(mfc, pd.DataFrame):
        raise TypeError("mfc must be a pandas DataFrame")
    _require_columns(mfc, "cat", "mean")
    if mfc.isna().any().any():
        raise ValueError("mfc must not contain missing values")
    if not mfc.empty and pd.api.types.infer_dtype(mfc["cat"]) != "string":
        raise TypeError("mfc['cat'] must contain strings")
    means = mfc["mean"]
    if means.dtype.kind not in "iuf" or (means < 0).any():
        raise ValueError("mfc['mean'] must contain non-negative numbers")


def _rank_labels(rows: pd.DataFrame, type: str, plot: bool) -> tuple[int, list[str]]:
    if type not in ("h", "g"):
        raise ValueError("type must be 'h' or 'g'")
    if not isinstance(plot, bool | np.bool_):
        raise TypeError("plot must be a boolean")
    if plot:
        raise NotImplementedError("plotting support is planned for a later phase")

    by_label = rows.groupby("label", sort=True)["cit"]
    if pd.api.types.is_integer_dtype(rows["cit"]):
        totals = by_label.sum()
    else:
        # R sums adjusted citations with extended precision before ranking ties.
        totals = by_label.agg(fsum)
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


def xd_index(
    df: pd.DataFrame,
    cat: str,
    id: str,
    cit: str,
    inst: str | None = None,
    mfc: pd.DataFrame | None = None,
    type: str = "h",
    dlm: str = ";",
    variant: str = "U",
    plot: bool = False,
) -> dict[str, int | list[str]]:
    """Compute an institution's expertise diversity index from subject categories.

    Parameters
    ----------
    df : pandas.DataFrame
        Bibliometric data with at least two rows and three columns.
    cat : str
        Column containing one or more subject categories per document.
    id : str
        Document identifier column. Rows with missing identifiers are dropped.
    cit : str
        Citation count column. Counts are coerced to non-negative integers.
        Rows with missing counts are dropped.
    inst : str, optional
        Column with the number of institutions per document. Required for
        the fractional variant, which divides citations by this count.
        Rows with missing counts are dropped for that variant.
    mfc : pandas.DataFrame, optional
        Population means for the field-normalised variant, with columns
        ``cat`` and ``mean``. Categories absent from the table are excluded.
        With no table, use sample means. Zero means are replaced with 0.01.
    type : {"h", "g"}, default "h"
        Rank rule applied to the category citation totals.
    dlm : str, default ";"
        Delimiter pattern for splitting categories.
    variant : {"U", "f", "FN"}, default "U"
        Unconditional, fractional, or field-normalised citation totals.
    plot : bool, default False
        Reserved for plotting support. True raises NotImplementedError.

    Returns
    -------
    dict
        ``value`` is the index and ``categories`` is the list of core categories
        ordered by descending citation total.

    References
    ----------
    Nandy, A., Lathabai, H. H., and Singh, V. K. (2023).
    x_d-index: An overall scholarly expertise index for the research portfolio
    management of institutions. Proceedings of ISSI. doi:10.5281/zenodo.8305585.
    """
    if variant not in ("U", "f", "FN"):
        raise ValueError("variant must be 'U', 'f', or 'FN'")
    if variant == "f" and not isinstance(inst, str):
        raise TypeError("inst must name a column for the fractional variant")
    if mfc is not None:
        _validate_field_means(mfc)

    rows = _label_citations(df, cat, id, cit, dlm, inst if variant == "f" else None)
    rows = rows.loc[rows["label"].ne("")]
    if variant == "f":
        rows = rows.assign(cit=rows["cit"] / rows["inst"])
    elif variant == "FN":
        rows = _field_normalise(rows, mfc)

    value, categories = _rank_labels(rows, type, plot)
    return {"value": value, "categories": categories}

"""Expertise indices based on keyword or category citation totals."""

from __future__ import annotations

import logging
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

__all__ = ["ivw_xd_index", "x_index", "xd_index"]

_logger = logging.getLogger(__name__)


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
    # x_index discards empty fields before trimming. Category indices check again.
    return rows.assign(label=rows["label"].str.strip(" \t\r\n"))


def _field_normalise(
    rows: pd.DataFrame, mfc: pd.DataFrame | None, label_key: str
) -> pd.DataFrame:
    if mfc is None:
        means = rows.groupby("label")["cit"].transform("mean")
    else:
        rows = rows.merge(
            mfc[[label_key, "mean"]].rename(columns={label_key: "label"}),
            on="label",
            how="left",
        ).dropna(subset=["mean"])
        means = rows["mean"]
    return rows.assign(cit=rows["cit"] / means.astype(float).replace(0, 0.01))


def _validate_label_statistic(
    table: pd.DataFrame, label_key: str, column: str, name: str
) -> None:
    if not isinstance(table, pd.DataFrame):
        raise TypeError(f"{name} must be a pandas DataFrame")
    _require_columns(table, label_key, column)
    if table.isna().any().any():
        raise ValueError(f"{name} must not contain missing values")
    if not table.empty and pd.api.types.infer_dtype(table[label_key]) != "string":
        raise TypeError(f"{name}['{label_key}'] must contain strings")
    values = table[column]
    if values.dtype.kind not in "iuf" or (values < 0).any():
        raise ValueError(f"{name}['{column}'] must contain non-negative numbers")


def _variant_citations(
    df: pd.DataFrame,
    label: str,
    id: str,
    cit: str,
    dlm: str,
    *,
    label_key: str,
    variant: str,
    inst: str | None,
    mfc: pd.DataFrame | None,
) -> pd.DataFrame:
    if variant not in ("U", "f", "FN"):
        raise ValueError("variant must be 'U', 'f', or 'FN'")
    if variant == "f" and not isinstance(inst, str):
        raise TypeError("inst must name a column for the fractional variant")
    if mfc is not None:
        _validate_label_statistic(mfc, label_key, "mean", "mfc")

    rows = _label_citations(df, label, id, cit, dlm, inst if variant == "f" else None)
    if label_key == "cat":
        rows = rows.loc[rows["label"].ne("")]
    if variant == "f":
        return rows.assign(cit=rows["cit"] / rows["inst"])
    if variant == "FN":
        return _field_normalise(rows, mfc, label_key)
    return rows


def _sample_variance(citations: pd.Series) -> float:
    if citations.size < 2:
        return np.nan
    # R centers the counts before summing squared deviations in extended precision.
    counts = citations.to_numpy(dtype=np.longdouble)
    centered = counts - float(counts.mean())
    return float(np.square(centered).sum() / (counts.size - 1))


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
    *,
    inst: str | None = None,
    mfc: pd.DataFrame | None = None,
    variant: str = "U",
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
    inst : str, optional
        Column with the number of institutions per document. Required for
        the fractional variant, which divides citations by this count.
        Rows with missing counts are dropped for that variant.
    mfc : pandas.DataFrame, optional
        Population means for the field-normalised variant, with columns
        ``kw`` and ``mean``. Keywords absent from the table are excluded.
        With no table, use sample means. Zero means are replaced with 0.01.
    variant : {"U", "f", "FN"}, default "U"
        Unconditional, fractional, or field-normalised citation totals.

    Returns
    -------
    dict
        ``value`` is the index and ``keywords`` is the list of core keywords
        ordered by descending citation total.

    References
    ----------
    Lathabai, H. H., Nandy, A., and Singh, V. K. (2021).
    Scientometrics 126, 9557–9583. doi:10.1007/s11192-021-04188-3.
    The Python fractional and field-normalised variants adapt the citation
    adjustments from xxdi's xd-index to keyword totals.
    """
    rows = _variant_citations(
        df, kw, id, cit, dlm, label_key="kw", variant=variant, inst=inst, mfc=mfc
    )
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
    rows = _variant_citations(
        df, cat, id, cit, dlm, label_key="cat", variant=variant, inst=inst, mfc=mfc
    )
    value, categories = _rank_labels(rows, type, plot)
    return {"value": value, "categories": categories}


def ivw_xd_index(
    df: pd.DataFrame,
    cat: str,
    id: str,
    cit: str,
    vfc: pd.DataFrame | None = None,
    type: str = "h",
    dlm: str = ";",
    plot: bool = False,
) -> dict[str, int | list[str]]:
    """Compute the inverse-variance-weighted expertise diversity index.

    Divide each document's citation count by the variance for its category,
    then rank categories by their total weighted citations.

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
    vfc : pandas.DataFrame, optional
        Population variances with columns ``cat`` and ``var``. When omitted,
        estimate the sample variance within each category. Categories without
        a variance are excluded. Zero variances are replaced with 0.01.
    type : {"h", "g"}, default "h"
        Rank rule applied to the weighted category citation totals.
    dlm : str, default ";"
        Delimiter pattern for splitting categories.
    plot : bool, default False
        Reserved for plotting support. True raises NotImplementedError.

    Returns
    -------
    dict
        ``value`` is the index and ``categories`` is the list of core categories
        ordered by descending weighted citation total.

    References
    ----------
    Nandy, A., Lathabai, H. H., and Singh, V. K. (2023).
    x_d-index: An overall scholarly expertise index for the research portfolio
    management of institutions. doi:10.5281/zenodo.8305585.
    The variance adjustment follows xxdi 1.26.8.
    """
    rows = _label_citations(df, cat, id, cit, dlm)
    rows = rows.loc[rows["label"].ne("")]
    if vfc is None:
        rows = rows.assign(var=rows.groupby("label")["cit"].transform(_sample_variance))
    else:
        _validate_label_statistic(vfc, "cat", "var", "vfc")
        rows = rows.merge(
            vfc[["cat", "var"]].rename(columns={"cat": "label"}),
            on="label",
            how="left",
        )

    missing = rows["var"].isna()
    if missing.any():
        _logger.info(
            "Excluding categories without citation variances (%d total).",
            rows.loc[missing, "label"].nunique(),
        )
        rows = rows.loc[~missing]
    variances = rows["var"].astype(float)
    zero = variances.eq(0)
    if zero.any():
        labels = rows.loc[zero, "label"].unique()
        _logger.info("Using variance 0.01 for %s.", ", ".join(labels))

    rows = rows.assign(cit=rows["cit"] / variances.mask(zero, 0.01))
    value, categories = _rank_labels(rows, type, plot)
    return {"value": value, "categories": categories}

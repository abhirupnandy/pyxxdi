"""Shared input validation, mirroring the ``checkmate`` assertions in xxdi (R).

These helpers back every public index function, so the same input rules
(shape, required columns, non-negative integer citations, non-missing ids)
only need to be gotten right once.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

__all__: list[str] = []


def _require_dataframe_shape(
    df: pd.DataFrame, min_rows: int = 2, min_cols: int = 1
) -> None:
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame")
    if df.shape[0] < min_rows or df.shape[1] < min_cols:
        raise ValueError(
            f"df must have at least {min_rows} rows and {min_cols} column(s)"
        )


def _require_columns(df: pd.DataFrame, *names: str | None) -> None:
    missing = [name for name in names if name is not None and name not in df.columns]
    if missing:
        raise KeyError(f"column(s) not found in df: {missing}")


def _citation_series(df: pd.DataFrame, cit: str) -> pd.Series:
    """Coerce ``df[cit]`` to a nullable integer Series, validating non-negativity."""
    series = df[cit]
    if not pd.api.types.is_integer_dtype(series):
        numeric = pd.to_numeric(series, errors="coerce")
        series = pd.Series(np.trunc(numeric), index=df.index).astype("Int64")
    else:
        series = series.astype("Int64")

    non_null = series.dropna()
    if (non_null < 0).any():
        raise ValueError(
            f"column '{cit}' must contain only non-negative citation counts"
        )
    return series


def _id_series(df: pd.DataFrame, id_col: str) -> pd.Series:
    """Validate ``df[id_col]`` has no missing values, and return it as strings."""
    series = df[id_col]
    if series.isna().any():
        raise ValueError(f"column '{id_col}' must not contain missing values")
    return series.astype(str)

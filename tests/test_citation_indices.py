"""Parity and edge-case tests for h_index and g_index."""

import numpy as np
import pandas as pd
import pytest

from pyxxdi import g_index, h_index


def test_h_index_matches_golden_fixture(wosdata, golden):
    expected = golden("h_index")["value"]
    result = h_index(df=wosdata, id="UT.Unique.WOS.ID", cit="Times.Cited.WoS.Core")
    assert result == expected


def test_g_index_matches_golden_fixture(wosdata, golden):
    expected = golden("g_index")["value"]
    result = g_index(df=wosdata, id="UT.Unique.WOS.ID", cit="Times.Cited.WoS.Core")
    assert result == expected


def test_h_index_without_id_column(wosdata, golden):
    expected = golden("h_index")["value"]
    assert h_index(df=wosdata, cit="Times.Cited.WoS.Core") == expected


@pytest.mark.parametrize(
    ("citations", "expected"),
    [
        ([0, 0, 0, 0], 0),
        ([10, 0, 0, 0], 1),
        ([1, 1, 1, 1], 1),
        ([4, 4, 4, 4], 4),
        ([5, 4, 3, 2, 1], 3),
        ([25, 8, 5, 3, 3], 3),
    ],
)
def test_h_index_known_values(citations, expected):
    df = pd.DataFrame({"cit": citations})
    assert h_index(df=df, cit="cit") == expected


@pytest.mark.parametrize(
    ("citations", "expected"),
    [
        ([0, 0, 0, 0], 0),
        ([9, 0], 2),
        ([4, 4, 4, 4], 4),
        ([25, 8, 5, 3, 3], 5),
    ],
)
def test_g_index_known_values(citations, expected):
    df = pd.DataFrame({"cit": citations})
    assert g_index(df=df, cit="cit") == expected


def test_h_index_drops_na_citations():
    df = pd.DataFrame({"cit": [5, 5, None, 5, 5, 5]})
    assert h_index(df=df, cit="cit") == 5


def test_g_index_drops_na_citations():
    df = pd.DataFrame({"cit": [9, None, 0]})
    assert g_index(df=df, cit="cit") == 2


def test_h_index_rejects_negative_citations():
    df = pd.DataFrame({"cit": [5, -1, 3]})
    with pytest.raises(ValueError):
        h_index(df=df, cit="cit")


def test_h_index_rejects_all_missing_citations():
    df = pd.DataFrame({"cit": [np.nan, np.nan]})
    with pytest.raises(ValueError):
        h_index(df=df, cit="cit")


def test_h_index_requires_known_column():
    df = pd.DataFrame({"cit": [1, 2]})
    with pytest.raises(KeyError):
        h_index(df=df, cit="missing_column")


def test_h_index_requires_minimum_rows():
    df = pd.DataFrame({"cit": [1]})
    with pytest.raises(ValueError):
        h_index(df=df, cit="cit")


def test_h_index_rejects_missing_id_values():
    df = pd.DataFrame({"id": ["a", None], "cit": [5, 5]})
    with pytest.raises(ValueError):
        h_index(df=df, id="id", cit="cit")


def test_h_index_plot_not_yet_implemented():
    df = pd.DataFrame({"id": ["a", "b"], "cit": [5, 5]})
    with pytest.raises(NotImplementedError):
        h_index(df=df, id="id", cit="cit", plot=True)

import pandas as pd
import pytest

from pyxxdi import x_index


@pytest.mark.parametrize("type", ["h", "g"])
def test_x_index_matches_r(wosdata, golden, type):
    assert x_index(
        wosdata, "Keywords.Plus", "UT.Unique.WOS.ID", "Times.Cited.WoS.Core", type=type
    ) == golden(f"x_index_{type}")


@pytest.mark.parametrize("dlm", [";", "/", ":", ",", r"(\|)"])
def test_x_index_splits_keywords_and_drops_missing_rows(dlm):
    separator = "|" if dlm == r"(\|)" else dlm
    df = pd.DataFrame(
        {
            "kw": [f"B{separator} A {separator}", "", None, "ignored", "ignored", "Z"],
            "id": ["one", "two", "three", None, "five", "six"],
            "cit": [3, 99, 99, 99, None, 0],
        }
    )
    assert x_index(df, "kw", "id", "cit", dlm=dlm) == {
        "value": 2,
        "keywords": ["A", "B"],
    }


def test_x_index_matches_r_for_whitespace_only_keyword():
    df = pd.DataFrame({"kw": [" ", ""], "id": [1, 2], "cit": [4, 0]})
    assert x_index(df, "kw", "id", "cit") == {"value": 1, "keywords": [""]}


def test_x_index_returns_zero_when_no_documents_are_cited():
    df = pd.DataFrame({"kw": ["A", "B"], "id": [1, 2], "cit": [0, 0]})
    assert x_index(df, "kw", "id", "cit") == {"value": 0, "keywords": []}

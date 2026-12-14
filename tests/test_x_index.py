import pandas as pd
import pytest

from pyxxdi import x_index, xd_index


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


@pytest.mark.parametrize(
    ("index", "key"), [(x_index, "keywords"), (xd_index, "categories")]
)
@pytest.mark.parametrize(
    ("variant", "type", "core"),
    [
        ("U", "h", ["A", "B", "D"]),
        ("U", "g", ["A", "B", "D", "C", "E"]),
        ("f", "h", ["B", "A", "D"]),
        ("f", "g", ["B", "A", "D", "C", "E"]),
        ("FN", "h", ["A", "B"]),
        ("FN", "g", ["A", "B", "D"]),
    ],
)
def test_expertise_variants_use_the_selected_rank_rule(index, key, variant, type, core):
    df = pd.DataFrame(
        {
            "label": ["B/A", "A", "C", "D", "D", "E", "A", "A", "B", "B"],
            "id": range(10),
            "cit": [12, 8, 3, 4, 6, 0, 4, 4, 4, 5],
            "institutions": [4, 4, 1, 2, 2, 1, 4, 4, 1, 1],
        }
    )
    result = index(
        df,
        "label",
        "id",
        "cit",
        type=type,
        dlm="/",
        variant=variant,
        inst="institutions",
    )
    assert result == {"value": len(core), key: core}


def test_x_index_uses_keyword_population_means():
    df = pd.DataFrame(
        {"keywords": ["A", "B", "C"], "id": [1, 2, 3], "cit": [2, 3, 100]}
    )
    means = pd.DataFrame({"kw": ["A", "B"], "mean": pd.array([1, 0], dtype="Int64")})
    assert x_index(df, "keywords", "id", "cit", variant="FN", mfc=means) == {
        "value": 2,
        "keywords": ["B", "A"],
    }


def test_fractional_x_index_drops_missing_institution_counts():
    df = pd.DataFrame(
        {
            "kw": ["A", "B", "C"],
            "id": [1, 2, 3],
            "cit": [4, 8, 100],
            "inst": [1, 4, None],
        }
    )
    assert x_index(df, "kw", "id", "cit", variant="f", inst="inst") == {
        "value": 2,
        "keywords": ["A", "B"],
    }

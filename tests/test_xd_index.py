import pandas as pd
import pytest

from pyxxdi import xd_index


@pytest.mark.parametrize("type", ["h", "g"])
def test_xd_index_matches_r(wosdata, golden, type):
    assert xd_index(
        wosdata, "WoS.Categories", "UT.Unique.WOS.ID", "Times.Cited.WoS.Core", type=type
    ) == golden(f"xd_index_{type}")


@pytest.fixture
def papers():
    return pd.DataFrame(
        {
            "cat": [" B/A ", "A", "C", "D", "D", "E", "Ignored", "A", " ", ""],
            "id": [1, 2, 3, 4, 5, 6, None, 8, 9, 10],
            "cit": [12, 8, 3, 4, 6, 0, 100, None, 100, 100],
            "inst": [4, 2, 1, 2, 2, 1, 1, 1, 1, 1],
        }
    )


@pytest.mark.parametrize(
    ("variant", "type", "categories"),
    [
        ("U", "h", ["A", "B", "D"]),
        ("U", "g", ["A", "B", "D", "C", "E"]),
        ("f", "h", ["A", "D", "B"]),
        ("f", "g", ["A", "D", "B", "C"]),
        ("FN", "h", ["A", "D"]),
        ("FN", "g", ["A", "D"]),
    ],
)
def test_xd_index_variants_match_r(papers, variant, type, categories):
    result = xd_index(
        papers, "cat", "id", "cit", "inst", type=type, dlm="/", variant=variant
    )
    assert result == {"value": len(categories), "categories": categories}


@pytest.mark.parametrize("type", ["h", "g"])
def test_xd_index_uses_population_means(papers, type):
    means = pd.DataFrame({"cat": ["A", "B", "C", "E"], "mean": [10, 2, 4, 0]})
    assert xd_index(
        papers, "cat", "id", "cit", mfc=means, type=type, dlm="/", variant="FN"
    ) == {"value": 2, "categories": ["B", "A"]}


def test_xd_index_uses_floor_for_zero_population_mean():
    papers = pd.DataFrame({"cat": ["A", "B"], "id": [1, 2], "cit": [1, 2]})
    means = pd.DataFrame({"cat": ["A", "B"], "mean": [0, 1]})
    assert xd_index(papers, "cat", "id", "cit", mfc=means, variant="FN") == {
        "value": 2,
        "categories": ["A", "B"],
    }


def test_xd_index_breaks_ties_in_normalised_totals_by_category():
    papers = pd.DataFrame(
        {"cat": ["A"] * 3 + ["B"] * 3, "id": range(6), "cit": [17, 44, 28, 2, 2, 2]}
    )
    assert xd_index(papers, "cat", "id", "cit", variant="FN") == {
        "value": 2,
        "categories": ["A", "B"],
    }


def test_fractional_xd_index_requires_positive_institution_counts(papers):
    papers.loc[0, "inst"] = 0
    with pytest.raises(ValueError, match="counts of at least 1"):
        xd_index(papers, "cat", "id", "cit", "inst", dlm="/", variant="f")

import logging

import pandas as pd
import pytest

from pyxxdi import ivw_xd_index


@pytest.mark.parametrize("type", ["h", "g"])
def test_ivw_xd_index_matches_r(wosdata, golden, type):
    assert ivw_xd_index(
        wosdata, "WoS.Categories", "UT.Unique.WOS.ID", "Times.Cited.WoS.Core", type=type
    ) == golden(f"ivw_xd_index_{type}")


@pytest.fixture
def papers():
    return pd.DataFrame(
        {
            "label": ["A/B", "A", "B", "C", "D", "D", " ", "A", "B"],
            "id": [1, 2, 3, 4, 5, 6, 7, None, 9],
            "cit": [2, 4, 2, 500, 0, 4, 100, 100, None],
        }
    )


@pytest.mark.parametrize(
    ("type", "categories"), [("h", ["B", "A"]), ("g", ["B", "A", "D"])]
)
def test_ivw_xd_index_estimates_variances(papers, type, categories, caplog):
    with caplog.at_level(logging.INFO, logger="pyxxdi._expertise"):
        result = ivw_xd_index(papers, "label", "id", "cit", type=type, dlm="/")
    assert result == {"value": len(categories), "categories": categories}
    assert (
        "Excluding categories without citation variances (1 total)." in caplog.messages
    )
    assert "Using variance 0.01 for B." in caplog.messages


def test_ivw_xd_index_uses_supplied_variances(papers):
    variances = pd.DataFrame(
        {"cat": ["A", "B", "C"], "var": pd.array([3, 0, 100], dtype="Int64")}
    )
    assert ivw_xd_index(papers, "label", "id", "cit", variances, type="g", dlm="/") == {
        "value": 3,
        "categories": ["B", "C", "A"],
    }


def test_ivw_xd_index_uses_sample_variance():
    papers = pd.DataFrame({"cat": ["A", "A"], "id": [1, 2], "cit": [1, 5]})
    assert ivw_xd_index(papers, "cat", "id", "cit") == {"value": 0, "categories": []}


def test_ivw_xd_index_keeps_label_order_when_variances_tie():
    papers = pd.DataFrame(
        {"cat": ["A"] * 3 + ["B"] * 3, "id": range(6), "cit": [1, 3, 4, 3, 4, 1]}
    )
    assert ivw_xd_index(papers, "cat", "id", "cit") == {
        "value": 2,
        "categories": ["A", "B"],
    }


def test_ivw_xd_index_rejects_negative_variances(papers):
    variances = pd.DataFrame({"cat": ["A"], "var": [-1]})
    with pytest.raises(ValueError, match="must contain non-negative numbers"):
        ivw_xd_index(papers, "label", "id", "cit", vfc=variances, dlm="/")


def test_ivw_xd_index_raises_when_no_variances_can_be_estimated():
    papers = pd.DataFrame({"cat": ["A", "B"], "id": [1, 2], "cit": [1, 2]})
    with pytest.raises(ValueError, match="citation vector must not be empty"):
        ivw_xd_index(papers, "cat", "id", "cit")

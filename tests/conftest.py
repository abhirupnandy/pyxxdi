"""Shared pytest fixtures: loading the R-generated golden fixtures."""

import json
from pathlib import Path

import pandas as pd
import pytest

GOLDEN_DIR = Path(__file__).parent / "data" / "golden"


@pytest.fixture(scope="session")
def wosdata() -> pd.DataFrame:
    return pd.read_csv(GOLDEN_DIR / "wosdata.csv")


@pytest.fixture(scope="session")
def golden():
    def _load(name: str):
        with open(GOLDEN_DIR / f"{name}.json") as f:
            return json.load(f)

    return _load

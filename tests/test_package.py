"""Smoke test for the pyxxdi package skeleton."""

import pyxxdi


def test_version_is_a_string() -> None:
    assert isinstance(pyxxdi.__version__, str)

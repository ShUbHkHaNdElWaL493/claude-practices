"""Shared pytest fixtures."""

import pytest


@pytest.fixture
def ramp() -> list[float]:
    """0.0, 1.0, ..., 9.0"""
    return [float(i) for i in range(10)]

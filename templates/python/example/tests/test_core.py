import pytest

from {{PY_PKG}} import movingAverage


def testAveragesEachWindow():
    assert movingAverage([1, 2, 3, 4], 2) == pytest.approx([1.5, 2.5, 3.5])


def testRejectsInvalidWindow():
    with pytest.raises(ValueError):
        movingAverage([1, 2, 3], 0)

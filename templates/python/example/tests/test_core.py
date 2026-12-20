import pytest

from {{PY_PKG}} import movingAverage


def testWindowOneReturnsInput(ramp):
    assert movingAverage(ramp, 1) == ramp


def testFullWindowReturnsSingleMean(ramp):
    assert movingAverage(ramp, len(ramp)) == [pytest.approx(4.5)]


@pytest.mark.parametrize(
    ("values", "window", "expected"),
    [
        ([1, 2, 3, 4], 2, [1.5, 2.5, 3.5]),
        ([5, 5, 5], 3, [5.0]),
        ([-1, 1, -1, 1], 2, [0.0, 0.0, 0.0]),
    ],
)
def testKnownValues(values, window, expected):
    assert movingAverage(values, window) == pytest.approx(expected)


@pytest.mark.parametrize("window", [0, -3])
def testNonPositiveWindowRaises(window):
    with pytest.raises(ValueError, match="positive"):
        movingAverage([1, 2, 3], window)


def testWindowLargerThanInputRaises():
    with pytest.raises(ValueError, match="larger"):
        movingAverage([1, 2], 3)

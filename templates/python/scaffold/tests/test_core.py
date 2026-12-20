import pytest

from {{PKG}} import moving_average


def test_window_one_returns_input(ramp):
    assert moving_average(ramp, 1) == ramp


def test_full_window_returns_single_mean(ramp):
    assert moving_average(ramp, len(ramp)) == [pytest.approx(4.5)]


@pytest.mark.parametrize(
    ("values", "window", "expected"),
    [
        ([1, 2, 3, 4], 2, [1.5, 2.5, 3.5]),
        ([5, 5, 5], 3, [5.0]),
        ([-1, 1, -1, 1], 2, [0.0, 0.0, 0.0]),
    ],
)
def test_known_values(values, window, expected):
    assert moving_average(values, window) == pytest.approx(expected)


@pytest.mark.parametrize("window", [0, -3])
def test_non_positive_window_raises(window):
    with pytest.raises(ValueError, match="positive"):
        moving_average([1, 2, 3], window)


def test_window_larger_than_input_raises():
    with pytest.raises(ValueError, match="larger"):
        moving_average([1, 2], 3)

"""Example module: replace it with real code and keep the tests next to it up to date."""

from collections.abc import Sequence


def moving_average(values: Sequence[float], window: int) -> list[float]:
    """Return the simple moving average of ``values`` over ``window`` samples.

    Raises:
        ValueError: if ``window`` is not positive or is larger than ``len(values)``.
    """
    if window <= 0:
        raise ValueError("window must be positive")
    if window > len(values):
        raise ValueError("window larger than number of values")
    total = sum(values[:window])
    result = [total / window]
    for i in range(window, len(values)):
        total += values[i] - values[i - window]
        result.append(total / window)
    return result

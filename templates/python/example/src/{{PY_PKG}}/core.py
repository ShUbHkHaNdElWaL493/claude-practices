"""Example module: replace it with real code and keep the tests next to it up to date."""

from collections.abc import Sequence

MIN_WINDOW = 1


def movingAverage(values: Sequence[float], window: int) -> list[float]:
    """Return the simple moving average of ``values`` over ``window`` samples.

    Raises:
        ValueError: if ``window`` is smaller than MIN_WINDOW or larger than ``len(values)``.
    """
    if window < MIN_WINDOW:
        raise ValueError("window must be positive")
    if window > len(values):
        raise ValueError("window larger than number of values")
    running_total = sum(values[:window])
    averages = [running_total / window]
    for index in range(window, len(values)):
        running_total += values[index] - values[index - window]
        averages.append(running_total / window)
    return averages

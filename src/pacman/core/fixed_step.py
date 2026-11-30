import math

from pacman.core.timer import TICKS_PER_SECOND

_TICK_ROUNDOFF_TOLERANCE = 1e-12


class FixedStepper:
    """Convert frame durations to a bounded number of fixed simulation ticks."""

    def __init__(self, tick_rate: int = TICKS_PER_SECOND, max_steps: int = 5) -> None:
        if tick_rate <= 0 or max_steps < 0:
            raise ValueError("Tick rate must be positive and step cap must be non-negative")
        self._tick_rate = tick_rate
        self._max_steps = max_steps
        self._fractional_ticks = 0.0

    def advance(self, elapsed_s: float) -> int:
        """Return due ticks, dropping excess whole ticks while keeping the fraction."""
        if not math.isfinite(elapsed_s) or elapsed_s < 0:
            raise ValueError("Elapsed time must be finite and non-negative")

        total_ticks = elapsed_s * self._tick_rate + self._fractional_ticks
        fraction, whole_ticks = math.modf(total_ticks)
        if 1.0 - fraction <= _TICK_ROUNDOFF_TOLERANCE:
            whole_ticks += 1
            fraction = 0.0

        self._fractional_ticks = fraction
        return int(min(whole_ticks, self._max_steps))

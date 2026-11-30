from __future__ import annotations

from enum import Enum


class Direction(Enum):
    """Cardinal directions in screen coordinates."""

    UP = (0, -1)
    LEFT = (-1, 0)
    DOWN = (0, 1)
    RIGHT = (1, 0)

    @property
    def dx(self) -> int:
        """Return the horizontal component of a unit step."""
        return self.value[0]

    @property
    def dy(self) -> int:
        """Return the vertical component of a unit step."""
        return self.value[1]

    @property
    def opposite(self) -> Direction:
        """Return the direction of a reversed step."""
        return Direction((-self.dx, -self.dy))

    @property
    def is_horizontal(self) -> bool:
        """Return whether this direction changes the horizontal coordinate."""
        return self.dx != 0


TIE_BREAK_ORDER = (Direction.UP, Direction.LEFT, Direction.DOWN, Direction.RIGHT)
CLOCKWISE_ORDER = (Direction.UP, Direction.RIGHT, Direction.DOWN, Direction.LEFT)

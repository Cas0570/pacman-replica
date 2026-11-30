from __future__ import annotations

from dataclasses import dataclass

from pacman.core.direction import Direction

_TILE_SIZE = 8
_CENTER_OFFSET_X = 3
_CENTER_OFFSET_Y = 4


@dataclass(frozen=True, slots=True)
class TilePos:
    """A column and row in the screen tile grid."""

    col: int
    row: int

    def step(self, direction: Direction, n: int = 1) -> TilePos:
        """Return the position after moving n tiles in the given direction."""
        return TilePos(self.col + direction.dx * n, self.row + direction.dy * n)

    def distance_sq(self, other: TilePos) -> int:
        """Return the squared Euclidean distance in tile coordinates."""
        return (self.col - other.col) ** 2 + (self.row - other.row) ** 2

    @property
    def center(self) -> PixelPos:
        """Return the actor center point for this tile."""
        return PixelPos(
            self.col * _TILE_SIZE + _CENTER_OFFSET_X,
            self.row * _TILE_SIZE + _CENTER_OFFSET_Y,
        )


@dataclass(frozen=True, slots=True)
class PixelPos:
    """An integer position in screen pixels."""

    x: int
    y: int

    @property
    def tile(self) -> TilePos:
        """Return the containing tile, including for negative coordinates."""
        return TilePos(self.x // _TILE_SIZE, self.y // _TILE_SIZE)

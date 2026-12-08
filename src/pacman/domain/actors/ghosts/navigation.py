"""Target-based direction choice for ghosts (MECHANICS 5.2)."""

from pacman.config.constants import TUNNEL_ROW
from pacman.core.direction import TIE_BREAK_ORDER, Direction
from pacman.core.geometry import PixelPos, TilePos
from pacman.domain.maze import Maze


def neighbor(tile: TilePos, direction: Direction) -> TilePos:
    """Return the adjacent tile, wrapping horizontally through the tunnel.

    Args:
        tile: The tile to step from.
        direction: The direction of the step.

    Returns:
        The neighbouring tile, with the column wrapped on the tunnel row.
    """
    target = tile.step(direction)
    if direction.is_horizontal and target.row == TUNNEL_ROW:
        center = target.center
        target = PixelPos(Maze.wrap_x(center.x), center.y).tile
    return target


def choose_direction(
    maze: Maze,
    tile: TilePos,
    current: Direction,
    target: TilePos,
    *,
    block_up: bool,
) -> Direction:
    """Pick the direction a ghost takes at the center of ``tile``.

    Directions are tried in tie-break order, skipping the reverse of
    ``current``, blocked neighbours and, when ``block_up`` is set, UP. The
    direction whose neighbour is closest to ``target`` (squared distance) wins;
    ties keep the earlier direction.

    Args:
        maze: The maze that decides passability.
        tile: The decision tile.
        current: The ghost's direction of travel into ``tile``.
        target: The target tile; may lie off-screen or inside a wall.
        block_up: Whether UP is forbidden here (no-up tile in scatter/chase).

    Returns:
        The chosen direction, or ``current`` when no direction qualifies.
    """
    # MECHANICS 5.2
    best = current
    best_distance: int | None = None
    for direction in TIE_BREAK_ORDER:
        if direction is current.opposite or (block_up and direction is Direction.UP):
            continue
        candidate = neighbor(tile, direction)
        if not maze.is_passable_for_ghost(candidate):
            continue
        distance = candidate.distance_sq(target)
        if best_distance is None or distance < best_distance:
            best, best_distance = direction, distance
    return best

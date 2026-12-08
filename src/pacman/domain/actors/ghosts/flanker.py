from pacman.config.constants import FLANKER_PIVOT_TILES, FLANKER_SCATTER_TARGET
from pacman.core.geometry import TilePos
from pacman.domain.actors.ghosts.ghost import Ghost
from pacman.domain.context import TickContext


class FlankerGhost(Ghost):
    """The ghost that cuts off the player opposite the chaser (MECHANICS 6.4)."""

    @property
    def scatter_target(self) -> TilePos:
        """Return the bottom-right scatter corner (MECHANICS 6.1)."""
        return FLANKER_SCATTER_TARGET

    def chase_target(self, ctx: TickContext) -> TilePos:
        """Return the pivot mirrored away from the chaser.

        The pivot lies two tiles ahead of the player (straight up when facing
        UP, MECHANICS 12). The target is ``pivot + (pivot - chaser tile)``.
        """
        pivot = ctx.player_tile.step(ctx.player_direction, FLANKER_PIVOT_TILES)
        chaser = ctx.chaser_tile
        return TilePos(2 * pivot.col - chaser.col, 2 * pivot.row - chaser.row)

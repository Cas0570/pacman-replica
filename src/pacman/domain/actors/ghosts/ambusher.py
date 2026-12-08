from pacman.config.constants import AMBUSHER_LOOKAHEAD_TILES, AMBUSHER_SCATTER_TARGET
from pacman.core.geometry import TilePos
from pacman.domain.actors.ghosts.ghost import Ghost
from pacman.domain.context import TickContext


class AmbusherGhost(Ghost):
    """The ghost that aims ahead of the player (MECHANICS 6.3)."""

    @property
    def scatter_target(self) -> TilePos:
        """Return the top-left scatter corner (MECHANICS 6.1)."""
        return AMBUSHER_SCATTER_TARGET

    def chase_target(self, ctx: TickContext) -> TilePos:
        """Return the tile four tiles ahead of the player.

        Facing UP aims straight up, without the arcade's leftward shift
        (MECHANICS 6.3, 12).
        """
        return ctx.player_tile.step(ctx.player_direction, AMBUSHER_LOOKAHEAD_TILES)

from pacman.config.constants import CHASER_SCATTER_TARGET
from pacman.core.geometry import TilePos
from pacman.domain.actors.ghosts.ghost import Ghost
from pacman.domain.context import TickContext


class ChaserGhost(Ghost):
    """The ghost that heads straight for the player (MECHANICS 6.2)."""

    @property
    def scatter_target(self) -> TilePos:
        """Return the top-right scatter corner (MECHANICS 6.1)."""
        return CHASER_SCATTER_TARGET

    def chase_target(self, ctx: TickContext) -> TilePos:
        """Return the player's tile (MECHANICS 6.2)."""
        return ctx.player_tile

from __future__ import annotations

from typing import TYPE_CHECKING, override

from pacman.config.constants import CHASER_SCATTER_TARGET, HOUSE_SLOT_CENTER
from pacman.domain.actors.ghosts.ghost import Ghost

if TYPE_CHECKING:
    from pacman.core.direction import Direction
    from pacman.core.geometry import PixelPos, TilePos
    from pacman.domain.actors.ghosts.states import GhostState
    from pacman.domain.context import TickContext


class ChaserGhost(Ghost):
    """The ghost that heads straight for the player and upgrades to Elroy (6.2, 6.6)."""

    def __init__(
        self,
        start: PixelPos,
        facing: Direction,
        state: GhostState | None = None,
        house_slot: PixelPos = HOUSE_SLOT_CENTER,
    ) -> None:
        """Place the chaser at its start pose with Elroy not suspended.

        Args:
            start: The start position.
            facing: The start direction.
            state: The start state; ``Roaming`` when omitted.
            house_slot: The slot where its eyes revive (MECHANICS 9.1).
        """
        super().__init__(start, facing, state, house_slot)
        self.__elroy_suspended = False

    @property
    def scatter_target(self) -> TilePos:
        """Return the top-right scatter corner (MECHANICS 6.1)."""
        return CHASER_SCATTER_TARGET

    @property
    def elroy_suspended(self) -> bool:
        """Return whether Elroy is suspended after a life was lost (MECHANICS 6.6)."""
        return self.__elroy_suspended

    def chase_target(self, ctx: TickContext) -> TilePos:
        """Return the player's tile (MECHANICS 6.2)."""
        return ctx.player_tile

    @override
    def elroy_level(self, ctx: TickContext) -> int:
        # MECHANICS 6.6, 3.1: from pellets remaining, unless suspended.
        if self.__elroy_suspended:
            return 0
        if ctx.pellets_remaining <= ctx.level.elroy2_dots:
            return 2
        if ctx.pellets_remaining <= ctx.level.elroy1_dots:
            return 1
        return 0

    @override
    def suspend_elroy(self) -> None:
        self.__elroy_suspended = True

    @override
    def resume_elroy(self) -> None:
        self.__elroy_suspended = False

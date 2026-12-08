from abc import ABC, abstractmethod

from pacman.core.direction import Direction
from pacman.core.geometry import PixelPos, TilePos
from pacman.domain.actors.actor import Actor
from pacman.domain.actors.ghosts.navigation import choose_direction, neighbor
from pacman.domain.context import TickContext
from pacman.domain.enums import GhostMode


class Ghost(Actor, ABC):
    """A target-seeking ghost that plans its turns one tile ahead.

    The ghost keeps two directions: ``turn``, taken at the center of the tile
    it occupies, and ``planned``, taken at the center of the following tile.
    Both are decided when the ghost enters a tile (MECHANICS 5.1).
    """

    def __init__(self, start: PixelPos, facing: Direction) -> None:
        super().__init__(start, facing)
        self.__turn = facing
        self.__planned = facing
        self.__needs_plan = True
        self.__reversal_pending = False

    @property
    def planned_direction(self) -> Direction:
        """Return the direction planned for the center of the next tile."""
        return self.__planned

    @property
    def reversal_pending(self) -> bool:
        """Return whether a forced reversal waits for the next tile."""
        return self.__reversal_pending

    @property
    @abstractmethod
    def scatter_target(self) -> TilePos:
        """Return the fixed target tile used in scatter mode."""

    @abstractmethod
    def chase_target(self, ctx: TickContext) -> TilePos:
        """Return this personality's target tile in chase mode."""

    def target_tile(self, ctx: TickContext) -> TilePos:
        """Return the tile the ghost steers toward in the current mode."""
        if ctx.global_mode is GhostMode.SCATTER:
            return self.scatter_target
        return self.chase_target(ctx)

    def request_reversal(self) -> None:
        """Order a reversal that takes effect on entering the next tile (MECHANICS 5.4)."""
        self.__reversal_pending = True

    def speed_pct(self, ctx: TickContext) -> int:
        """Return the level's normal ghost speed."""
        return ctx.level.ghost_speed_pct

    def reset(self, start: PixelPos, facing: Direction) -> None:
        """Restore the spawn pose and clear plans and pending reversals."""
        super().reset(start, facing)
        self.__turn = facing
        self.__planned = facing
        self.__needs_plan = True
        self.__reversal_pending = False

    def _step_pixel(self, ctx: TickContext) -> None:
        if self.__needs_plan:
            self.__needs_plan = False
            self.__plan_after(self.tile, self.direction, ctx)
        if self._is_at_tile_center() and self.__turn is not self.direction:
            self._set_direction(self.__turn)

        before = self.tile
        self._move_px(self.direction)
        if self.tile != before:
            self.__enter_tile(ctx)

    def __enter_tile(self, ctx: TickContext) -> None:
        # MECHANICS 5.4: a pending reversal turns the ghost back at the tile edge.
        if self.__reversal_pending:
            self.__reversal_pending = False
            reverse = self.direction.opposite
            self._set_direction(reverse)
            self.__turn = reverse
            self.__planned = self.__decide(neighbor(self.tile, reverse), reverse, ctx)
            return
        # MECHANICS 5.1
        self.__plan_after(self.tile, self.__planned, ctx)

    def __plan_after(self, tile: TilePos, turn: Direction, ctx: TickContext) -> None:
        """Take ``turn`` at the center of ``tile`` and plan for the tile after it."""
        self.__turn = turn
        self.__planned = self.__decide(neighbor(tile, turn), turn, ctx)

    def __decide(self, tile: TilePos, current: Direction, ctx: TickContext) -> Direction:
        # MECHANICS 5.2, 1.3
        return choose_direction(
            ctx.maze,
            tile,
            current,
            self.target_tile(ctx),
            block_up=ctx.maze.is_no_up(tile),
        )

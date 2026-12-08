from __future__ import annotations

from abc import ABC, abstractmethod

from pacman.core.direction import Direction
from pacman.core.geometry import PixelPos, TilePos
from pacman.domain.actors.actor import Actor
from pacman.domain.actors.ghosts.navigation import neighbor
from pacman.domain.actors.ghosts.states import GhostState, Roaming
from pacman.domain.context import TickContext
from pacman.domain.enums import GhostMode


class Ghost(Actor, ABC):
    """A target-seeking ghost that delegates its behaviour to a ``GhostState``.

    While navigating, the ghost keeps two directions: ``turn``, taken at the
    center of the tile it occupies, and ``planned``, taken at the center of the
    following tile. Both are decided when the ghost enters a tile
    (MECHANICS 5.1); the current state chooses them (ARCHITECTURE 4.3).
    """

    def __init__(self, start: PixelPos, facing: Direction, state: GhostState | None = None) -> None:
        super().__init__(start, facing)
        self.__state: GhostState = state or Roaming()
        self.__turn = facing
        self.__planned = facing
        self.__needs_plan = True
        self.__reversal_pending = False

    @property
    def state(self) -> GhostState:
        """Return the ghost's current behaviour state."""
        return self.__state

    @property
    def is_waiting(self) -> bool:
        """Return whether the ghost waits in the house for its release (MECHANICS 9.2)."""
        return self.__state.is_waiting

    @property
    def is_frightened(self) -> bool:
        """Return whether the ghost is frightened, inside or outside the house (MECHANICS 8.1)."""
        return self.__state.is_frightened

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

    def mode_target(self, ctx: TickContext) -> TilePos:
        """Return the scatter or chase target for the current global mode."""
        if ctx.global_mode is GhostMode.SCATTER:
            return self.scatter_target
        return self.chase_target(ctx)

    def target_tile(self, ctx: TickContext) -> TilePos:
        """Return the tile the ghost steers toward in its current state."""
        return self.__state.target_tile(self, ctx)

    def speed_pct(self, ctx: TickContext) -> float:
        """Return this tick's speed, chosen by the current state (MECHANICS 5.5)."""
        return self.__state.speed_pct(self, ctx)

    def change_state(self, state: GhostState) -> None:
        """Switch to another behaviour state; states call this for their transitions."""
        self.__state = state

    def release(self) -> None:
        """Let a waiting ghost leave the house (MECHANICS 9.6); others ignore it."""
        self.__state.release(self)

    def on_mode_change(self) -> None:
        """React to a scatter/chase change: reverse outside, remember inside (5.4, 9.6)."""
        self.__state.on_mode_change(self)

    def on_energizer(self, frightens: bool) -> None:
        """React to an energizer: reverse and, if ``frightens``, turn frightened (8.1)."""
        self.__state.on_energizer(self, frightens)

    def on_fright_end(self) -> None:
        """Return a frightened ghost to scatter/chase without reversing (MECHANICS 8.3)."""
        self.__state.on_fright_end(self)

    def request_reversal(self) -> None:
        """Order a reversal that takes effect on entering the next tile (MECHANICS 5.4)."""
        self.__reversal_pending = True

    def restart_navigation(self, facing: Direction) -> None:
        """Face ``facing`` and plan afresh from the current tile on the next pixel."""
        self._set_direction(facing)
        self.__turn = facing
        self.__planned = facing
        self.__needs_plan = True
        self.__reversal_pending = False

    def walk_pixel(self, direction: Direction) -> None:
        """Face ``direction`` and move one pixel along a fixed path (house states)."""
        self._set_direction(direction)
        self._move_px(direction)

    def navigate_pixel(self, ctx: TickContext) -> None:
        """Move one pixel through the maze, turning and planning per MECHANICS 5.1."""
        if self.__needs_plan:
            self.__needs_plan = False
            self.__plan_after(self.tile, self.direction, ctx)
        if self._is_at_tile_center() and self.__turn is not self.direction:
            self._set_direction(self.__turn)

        before = self.tile
        self._move_px(self.direction)
        if self.tile != before:
            self.__enter_tile(ctx)

    def reset(self, start: PixelPos, facing: Direction, state: GhostState | None = None) -> None:
        """Restore a spawn pose and state and clear plans and pending reversals."""
        super().reset(start, facing)
        self.__state = state or Roaming()
        self.restart_navigation(facing)

    def _step_pixel(self, ctx: TickContext) -> None:
        self.__state.step_pixel(self, ctx)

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
        return self.__state.plan(self, tile, current, ctx)

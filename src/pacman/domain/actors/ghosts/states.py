"""Ghost behaviour states (State pattern, ARCHITECTURE 4.3).

A ``Ghost`` delegates its speed, its per-pixel movement, its turn planning,
its target and its reactions to a scatter/chase change, an energizer and the
end of a fright to the current state; states decide their own transitions
through ``ghost.change_state``.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Final, override

from pacman.config.constants import (
    EYES_SPEED_PCT,
    EYES_TARGET_TILE,
    HOUSE_BOUNCE_PX,
    HOUSE_ENTRY_X,
    HOUSE_EXIT,
    HOUSE_SLOT_CENTER,
    HOUSE_SPEED_PCT,
)
from pacman.core.direction import Direction
from pacman.domain.actors.ghosts.navigation import choose_direction, choose_random_direction

if TYPE_CHECKING:
    from pacman.core.geometry import PixelPos, TilePos
    from pacman.domain.actors.ghosts.ghost import Ghost
    from pacman.domain.context import TickContext

# MECHANICS 9.2: waiting ghosts bounce around the slot row.
_BOUNCE_TOP_Y: Final = HOUSE_SLOT_CENTER.y - HOUSE_BOUNCE_PX
_BOUNCE_BOTTOM_Y: Final = HOUSE_SLOT_CENTER.y + HOUSE_BOUNCE_PX


def _at_house_entry(position: PixelPos) -> bool:
    """Return whether eyes at ``position`` turn down into the house (MECHANICS 9.1)."""
    return position.x == HOUSE_ENTRY_X and position.tile.row == EYES_TARGET_TILE.row


class GhostState(ABC):
    """One behaviour of a ghost; the ghost forwards its per-tick work here."""

    @abstractmethod
    def speed_pct(self, ghost: Ghost, ctx: TickContext) -> float:
        """Return the ghost's speed for this tick (MECHANICS 5.5)."""

    def step_pixel(self, ghost: Ghost, ctx: TickContext) -> None:
        """Move the ghost one pixel; navigating states use the maze navigation."""
        ghost.navigate_pixel(ctx)

    def plan(self, ghost: Ghost, tile: TilePos, current: Direction, ctx: TickContext) -> Direction:
        """Choose the direction to take at the center of ``tile`` (MECHANICS 5.2).

        Args:
            ghost: The ghost that plans.
            tile: The tile the decision is for.
            current: The direction the ghost enters ``tile`` with.
            ctx: The tick's read-only game state.

        Returns:
            The direction to take at the center of ``tile``.
        """
        return choose_direction(
            ctx.maze,
            tile,
            current,
            self.target_tile(ghost, ctx),
            block_up=self._obeys_no_up_tiles and ctx.maze.is_no_up(tile),
        )

    def target_tile(self, ghost: Ghost, ctx: TickContext) -> TilePos:
        """Return the tile the ghost steers toward; the scatter/chase target by default."""
        return ghost.mode_target(ctx)

    def release(self, ghost: Ghost) -> None:  # noqa: ARG002 - Only a waiting ghost uses it.
        """Start leaving the house; only a waiting ghost reacts."""
        return  # A ghost that is not waiting is already out or on its way.

    def on_mode_change(self, ghost: Ghost) -> None:
        """React to a scatter/chase change: a ghost outside the house reverses (5.4)."""
        ghost.request_reversal()

    def on_energizer(self, ghost: Ghost, frightens: bool) -> None:  # noqa: ARG002 - Roaming and house states use it.
        """React to an energizer; by default nothing changes (eyes, MECHANICS 8.1)."""
        return  # Eyes and already frightened ghosts are unaffected.

    def on_fright_end(self, ghost: Ghost) -> None:  # noqa: ARG002 - Frightened and house states use it.
        """React to the end of a fright; by default nothing changes (MECHANICS 8.3)."""
        return  # Only frightened ghosts return to scatter/chase.

    @property
    def is_waiting(self) -> bool:
        """Return whether the ghost waits in the house for its release."""
        return False

    @property
    def is_frightened(self) -> bool:
        """Return whether the ghost is frightened (blue)."""
        return False

    @property
    def is_eyes(self) -> bool:
        """Return whether only the ghost's eyes remain (eaten, MECHANICS 9.1)."""
        return False

    @property
    def is_lethal(self) -> bool:
        """Return whether touching the ghost kills the player."""
        return True

    @property
    def is_edible(self) -> bool:
        """Return whether the player can eat the ghost."""
        return False

    @property
    def can_use_door(self) -> bool:
        """Return whether the ghost may pass the house door."""
        return False

    @property
    def _obeys_no_up_tiles(self) -> bool:
        """Return whether the no-up tiles restrict this state (MECHANICS 1.3)."""
        return True


class _InsideHouse(GhostState, ABC):
    """A state inside the house: half speed, remembers mode changes (5.4, 9.6).

    A ghost in the house also turns frightened on an energizer but stays inside
    until released (MECHANICS 8.1).
    """

    def __init__(self, mode_changed: bool = False, frightened: bool = False) -> None:
        self._mode_changed = mode_changed
        self._frightened = frightened

    @property
    def mode_changed(self) -> bool:
        """Return whether the scatter/chase mode changed while the ghost was inside."""
        return self._mode_changed

    @override
    def speed_pct(self, ghost: Ghost, ctx: TickContext) -> float:
        # MECHANICS 5.5 rule 2
        return HOUSE_SPEED_PCT

    @override
    def on_mode_change(self, ghost: Ghost) -> None:
        # MECHANICS 5.4: no reversal inside the house, only the memory of 9.6.
        self._mode_changed = True

    @override
    def on_energizer(self, ghost: Ghost, frightens: bool) -> None:
        # MECHANICS 8.1: frightened too, but no reversal and no exit.
        if frightens:
            self._frightened = True

    @override
    def on_fright_end(self, ghost: Ghost) -> None:
        self._frightened = False

    @property
    @override
    def is_frightened(self) -> bool:
        return self._frightened

    @property
    @override
    def is_lethal(self) -> bool:
        return not self._frightened

    @property
    @override
    def is_edible(self) -> bool:
        return self._frightened


class WaitingInHouse(_InsideHouse):
    """Bounce up and down in the house slot until released (MECHANICS 9.2)."""

    @override
    def step_pixel(self, ghost: Ghost, ctx: TickContext) -> None:
        y = ghost.position.y
        direction = Direction.UP if ghost.direction is Direction.UP else Direction.DOWN
        if direction is Direction.UP and y <= _BOUNCE_TOP_Y:
            direction = Direction.DOWN
        elif direction is Direction.DOWN and y >= _BOUNCE_BOTTOM_Y:
            direction = Direction.UP
        ghost.walk_pixel(direction)

    @override
    def release(self, ghost: Ghost) -> None:
        ghost.change_state(LeavingHouse(self._mode_changed, self._frightened))

    @property
    @override
    def is_waiting(self) -> bool:
        return True


class LeavingHouse(_InsideHouse):
    """Follow the fixed exit path: sideways to x = 111, then up to the exit (9.6)."""

    @override
    def step_pixel(self, ghost: Ghost, ctx: TickContext) -> None:
        position = ghost.position
        if position.x != HOUSE_EXIT.x:
            ghost.walk_pixel(Direction.RIGHT if position.x < HOUSE_EXIT.x else Direction.LEFT)
        elif position.y != HOUSE_EXIT.y:
            ghost.walk_pixel(Direction.UP if position.y > HOUSE_EXIT.y else Direction.DOWN)
        if ghost.position == HOUSE_EXIT:
            # MECHANICS 9.6: LEFT, or RIGHT after a mode change while inside.
            ghost.restart_navigation(Direction.RIGHT if self._mode_changed else Direction.LEFT)
            # MECHANICS 8.1: a ghost released during a fright leaves frightened.
            ghost.change_state(Frightened() if self._frightened else Roaming())

    @property
    @override
    def can_use_door(self) -> bool:
        return True


class Roaming(GhostState):
    """Navigate toward the scatter or chase target (MECHANICS 5, 6, 7)."""

    @override
    def speed_pct(self, ghost: Ghost, ctx: TickContext) -> float:
        # MECHANICS 5.5 rules 3, 5 and 6
        if ctx.maze.is_tunnel(ghost.tile):
            return ctx.level.ghost_tunnel_speed_pct
        return ghost.roaming_speed_pct(ctx)

    @override
    def on_energizer(self, ghost: Ghost, frightens: bool) -> None:
        # MECHANICS 8.1, 5.4: reverse; on levels with a fright also turn frightened.
        ghost.request_reversal()
        if frightens:
            ghost.change_state(Frightened())


class Frightened(GhostState):
    """Wander at random, slowly and edible (MECHANICS 8)."""

    @override
    def speed_pct(self, ghost: Ghost, ctx: TickContext) -> float:
        # MECHANICS 5.5 rules 3 and 4
        if ctx.maze.is_tunnel(ghost.tile):
            return ctx.level.ghost_tunnel_speed_pct
        return ctx.level.fright_ghost_speed_pct

    @override
    def plan(self, ghost: Ghost, tile: TilePos, current: Direction, ctx: TickContext) -> Direction:
        # MECHANICS 8.2: random clockwise choice; no-up tiles are ignored.
        return choose_random_direction(ctx.maze, tile, current, ctx.rng)

    @override
    def on_fright_end(self, ghost: Ghost) -> None:
        # MECHANICS 8.3: back to the current scatter/chase mode without reversing.
        ghost.change_state(Roaming())

    @property
    @override
    def is_frightened(self) -> bool:
        return True

    @property
    @override
    def is_lethal(self) -> bool:
        return False

    @property
    @override
    def is_edible(self) -> bool:
        return True


class Eyes(GhostState):
    """Return to the house after being eaten (MECHANICS 9.1).

    The eyes navigate toward (13, 14) at eyes speed, ignoring the no-up
    tiles, and enter the house when they are on row 14 at x = 111.
    """

    @override
    def speed_pct(self, ghost: Ghost, ctx: TickContext) -> float:
        # MECHANICS 5.5 rule 1
        return EYES_SPEED_PCT

    @override
    def step_pixel(self, ghost: Ghost, ctx: TickContext) -> None:
        # MECHANICS 9.1: eaten right at the entry, the eyes go straight down.
        if _at_house_entry(ghost.position):
            entering = EnteringHouse()
            ghost.change_state(entering)
            entering.step_pixel(ghost, ctx)
            return
        ghost.navigate_pixel(ctx)
        if _at_house_entry(ghost.position):
            ghost.change_state(EnteringHouse())

    @override
    def target_tile(self, ghost: Ghost, ctx: TickContext) -> TilePos:
        return EYES_TARGET_TILE

    @property
    @override
    def is_eyes(self) -> bool:
        return True

    @property
    @override
    def is_lethal(self) -> bool:
        return False

    @property
    @override
    def can_use_door(self) -> bool:
        return True

    @property
    @override
    def _obeys_no_up_tiles(self) -> bool:
        return False


class EnteringHouse(_InsideHouse):
    """Eyes going down into the house to their slot, where they revive (MECHANICS 9.1).

    Straight down to y = 140, then sideways to the ghost's own slot. The ghost
    is still eyes on the way, so it moves at eyes speed (5.5 rule 1). A
    scatter/chase change meanwhile counts as one while inside (9.6).
    """

    @override
    def speed_pct(self, ghost: Ghost, ctx: TickContext) -> float:
        # MECHANICS 5.5: rule 1 (eyes) comes before rule 2 (in the house).
        return EYES_SPEED_PCT

    @override
    def step_pixel(self, ghost: Ghost, ctx: TickContext) -> None:
        slot = ghost.house_slot
        position = ghost.position
        if position.y != slot.y:
            ghost.walk_pixel(Direction.DOWN if position.y < slot.y else Direction.UP)
        elif position.x != slot.x:
            ghost.walk_pixel(Direction.RIGHT if position.x < slot.x else Direction.LEFT)
        if ghost.position == slot:
            # MECHANICS 9.1: revive, no longer frightened.
            ghost.revive(self._mode_changed)

    @override
    def on_energizer(self, ghost: Ghost, frightens: bool) -> None:
        return  # MECHANICS 8.1: eyes are unaffected.

    @property
    @override
    def is_eyes(self) -> bool:
        return True

    @property
    @override
    def is_lethal(self) -> bool:
        return False

    @property
    @override
    def can_use_door(self) -> bool:
        return True

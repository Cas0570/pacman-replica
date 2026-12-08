from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

from pacman.config.constants import (
    DOT_PAUSE_TICKS,
    DOT_POINTS,
    ENERGIZER_PAUSE_TICKS,
    ENERGIZER_POINTS,
    PLAYER_START,
    TICK_RATE,
)
from pacman.core.direction import Direction
from pacman.core.geometry import TilePos
from pacman.core.intent import Intent
from pacman.domain.actors.ghosts.factory import create_ghosts
from pacman.domain.actors.ghosts.ghost import Ghost
from pacman.domain.actors.player import Player
from pacman.domain.context import TickContext
from pacman.domain.enums import GhostId, GhostMode, PelletKind
from pacman.domain.events import DomainEvent, EnergizerEaten, PelletEaten
from pacman.domain.levels import LevelSpec, level_spec
from pacman.domain.maze import Maze
from pacman.domain.mode_controller import ModeController
from pacman.domain.pellets import PelletField

# MECHANICS 11.1 and 4.5
_POINTS = MappingProxyType({PelletKind.DOT: DOT_POINTS, PelletKind.ENERGIZER: ENERGIZER_POINTS})
_PAUSE_TICKS = MappingProxyType(
    {PelletKind.DOT: DOT_PAUSE_TICKS, PelletKind.ENERGIZER: ENERGIZER_PAUSE_TICKS}
)
# Temporary until the ghost-house rules (T406): release one waiting ghost every 4 s.
_TEMP_RELEASE_INTERVAL_TICKS: Final = 4 * TICK_RATE


class World:
    """Aggregate the maze, pellets, player and ghosts and run one PLAYING tick at a time."""

    def __init__(self, maze: Maze, level: int = 1) -> None:
        """Fill the maze's pellets and place the player and ghosts at their start poses.

        Args:
            maze: The maze layout to play in.
            level: The 1-based level number.
        """
        self.__maze = maze
        self.__level = level_spec(level)
        self.__pellets = PelletField.from_maze(maze)
        self.__player = Player(PLAYER_START, Direction.LEFT)
        self.__modes = ModeController(level)
        self.__ghosts = create_ghosts()
        self.__release_ticks = 0  # temporary until T406
        self.__score = 0

    @property
    def maze(self) -> Maze:
        """Return the maze layout."""
        return self.__maze

    @property
    def level(self) -> LevelSpec:
        """Return the current level's parameters."""
        return self.__level

    @property
    def pellets(self) -> PelletField:
        """Return the live pellet field."""
        return self.__pellets

    @property
    def player(self) -> Player:
        """Return the player actor."""
        return self.__player

    @property
    def ghosts(self) -> Mapping[GhostId, Ghost]:
        """Return the ghosts by id, in processing order (MECHANICS 2.1 step 5)."""
        return MappingProxyType(self.__ghosts)

    @property
    def mode(self) -> GhostMode:
        """Return the current scheduled scatter/chase mode."""
        return self.__modes.mode

    def ghost_targets(self) -> Mapping[GhostId, TilePos]:
        """Return each ghost's current target tile for this tick's state."""
        ctx = self.__context()
        return MappingProxyType(
            {ghost_id: ghost.target_tile(ctx) for ghost_id, ghost in self.__ghosts.items()}
        )

    @property
    def score(self) -> int:
        """Return the running score."""
        return self.__score

    def step(self, intent: Intent) -> list[DomainEvent]:
        """Run one PLAYING tick in the order of MECHANICS 2.1 and return its events."""
        # MECHANICS 2.1 step 1: read the input intent.
        if intent.direction is not None:
            self.__player.set_desired(intent.direction)
        # Step 2: advance the scatter/chase timer; a change reverses the ghosts outside
        # the house and is remembered by those inside (MECHANICS 5.4, 9.6).
        events: list[DomainEvent] = []
        mode_change = self.__modes.tick()
        if mode_change is not None:
            for ghost in self.__ghosts.values():
                ghost.on_mode_change()
            events.append(mode_change)
        # Step 3: move the player (Player skips movement during eating pauses)
        # and eat the pellet on his tile.
        self.__player.tick(self.__context())
        events.extend(self.__eat_pellet())
        # Step 4: ghost-house release logic.
        self.__release_temporarily()
        # Step 5: move each ghost in personality order; each sees the moves before it.
        for ghost in self.__ghosts.values():
            ghost.tick(self.__context())
        # Step 8: emit the tick's events.
        return events

    def __eat_pellet(self) -> list[DomainEvent]:
        """Eat the pellet on the player's tile, if any (MECHANICS 4.5, 11.1)."""
        kind = self.__pellets.eat(self.__player.tile)
        if kind is None:
            return []
        points = _POINTS[kind]
        self.__score += points
        self.__player.start_eating_pause(_PAUSE_TICKS[kind])
        position = self.__player.position
        events: list[DomainEvent] = [PelletEaten(kind, points, position)]
        if kind is PelletKind.ENERGIZER:
            events.append(EnergizerEaten(position))
        return events

    def __release_temporarily(self) -> None:
        """Release the first waiting ghost every 4 s; T406 replaces this rule."""
        self.__release_ticks += 1
        if self.__release_ticks < _TEMP_RELEASE_INTERVAL_TICKS:
            return
        self.__release_ticks = 0
        waiting = next((ghost for ghost in self.__ghosts.values() if ghost.is_waiting), None)
        if waiting is not None:
            waiting.release()

    def __context(self) -> TickContext:
        """Build the read-only view the actors see this tick."""
        # No frights until T405.
        return TickContext(
            maze=self.__maze,
            level=self.__level,
            global_mode=self.__modes.mode,
            fright_active=False,
            player_tile=self.__player.tile,
            player_direction=self.__player.direction,
            chaser_tile=self.__ghosts[GhostId.CHASER].tile,
            pellets_remaining=self.__pellets.remaining,
        )

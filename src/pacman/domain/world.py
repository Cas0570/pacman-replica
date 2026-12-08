from __future__ import annotations

from types import MappingProxyType

from pacman.config.constants import (
    DOT_PAUSE_TICKS,
    DOT_POINTS,
    ENERGIZER_PAUSE_TICKS,
    ENERGIZER_POINTS,
    HOUSE_EXIT,
    PLAYER_START,
)
from pacman.core.direction import Direction
from pacman.core.intent import Intent
from pacman.domain.actors.player import Player
from pacman.domain.context import TickContext
from pacman.domain.enums import GhostMode, PelletKind
from pacman.domain.events import DomainEvent, EnergizerEaten, PelletEaten
from pacman.domain.levels import LevelSpec, level_spec
from pacman.domain.maze import Maze
from pacman.domain.pellets import PelletField

# MECHANICS 11.1 and 4.5
_POINTS = MappingProxyType({PelletKind.DOT: DOT_POINTS, PelletKind.ENERGIZER: ENERGIZER_POINTS})
_PAUSE_TICKS = MappingProxyType(
    {PelletKind.DOT: DOT_PAUSE_TICKS, PelletKind.ENERGIZER: ENERGIZER_PAUSE_TICKS}
)


class World:
    """Aggregate the maze, pellets and player and run one PLAYING tick at a time."""

    def __init__(self, maze: Maze, level: int = 1) -> None:
        """Fill the maze's pellets and place the player at his start pose."""
        self.__maze = maze
        self.__level = level_spec(level)
        self.__pellets = PelletField.from_maze(maze)
        self.__player = Player(PLAYER_START, Direction.LEFT)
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
    def score(self) -> int:
        """Return the running score."""
        return self.__score

    def step(self, intent: Intent) -> list[DomainEvent]:
        """Run one PLAYING tick in the order of MECHANICS 2.1 and return its events."""
        # MECHANICS 2.1 step 1: read the input intent.
        if intent.direction is not None:
            self.__player.set_desired(intent.direction)
        # Step 3: move the player (Player skips movement during eating pauses).
        self.__player.tick(self.__context())
        # Step 3: eat the pellet on his tile; step 8: emit the tick's events.
        return self.__eat_pellet()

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

    def __context(self) -> TickContext:
        """Build the read-only view the actors see this tick."""
        # No ghosts yet (P4): scatter is the opening mode (MECHANICS 7) and the
        # chaser tile is its start tile until ghosts exist.
        return TickContext(
            maze=self.__maze,
            level=self.__level,
            global_mode=GhostMode.SCATTER,
            fright_active=False,
            player_tile=self.__player.tile,
            player_direction=self.__player.direction,
            chaser_tile=HOUSE_EXIT.tile,
            pellets_remaining=self.__pellets.remaining,
        )

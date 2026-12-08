from dataclasses import dataclass

from pacman.core.direction import Direction
from pacman.core.geometry import TilePos
from pacman.core.rng import GameRng
from pacman.domain.enums import GhostMode
from pacman.domain.levels import LevelSpec
from pacman.domain.maze import Maze


@dataclass(frozen=True, slots=True)
class TickContext:
    """Game state available to an actor during a simulation tick.

    All fields are read-only except ``rng``, the injected game RNG that
    frightened ghosts draw from (MECHANICS 8.2).
    """

    maze: Maze
    level: LevelSpec
    global_mode: GhostMode
    fright_active: bool
    player_tile: TilePos
    player_direction: Direction
    chaser_tile: TilePos
    pellets_remaining: int
    rng: GameRng

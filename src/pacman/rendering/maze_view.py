import pygame

from pacman.config.constants import (
    ENERGIZER_BLINK_TICKS,
    MAZE_FLASH_TICKS,
    SCREEN_COLS,
    SCREEN_HEIGHT,
    SCREEN_ROWS,
    SCREEN_WIDTH,
    TILE_SIZE,
)
from pacman.core.direction import Direction
from pacman.core.geometry import TilePos
from pacman.domain.enums import PelletKind
from pacman.domain.maze import Maze
from pacman.domain.pellets import PelletField
from pacman.domain.tile import TileType
from pacman.resources.theme import Theme

_DOOR_HEIGHT = 2
_DOT_SIZE = 2
_ENERGIZER_RADIUS = 4
# MECHANICS 2.2: four full flashes, each with a bright and a normal phase.
_FLASH_COUNT = 4
_FLASH_PHASE_TICKS = MAZE_FLASH_TICKS // (_FLASH_COUNT * 2)


class MazeView:
    """Draw the fixed maze in either of its cached wall palettes."""

    def __init__(self, maze: Maze, theme: Theme) -> None:
        self._normal = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self._bright = self._normal.copy()
        self._flashing = False
        self._flash_tick = 0

        colors = theme.colors
        layers = ((self._normal, colors["wall"]), (self._bright, colors["wall_flash"]))
        for layer, _ in layers:
            layer.fill(colors["background"])

        for row in range(SCREEN_ROWS):
            for col in range(SCREEN_COLS):
                tile = TilePos(col, row)
                tile_type = maze.tile_type(tile)
                if tile_type is TileType.WALL:
                    continue

                left, top = col * TILE_SIZE, row * TILE_SIZE
                # Wall lines stay inside the open tile (last pixel row/column), so a
                # corridor is 6 free pixels wide and an even 2 px dot centres exactly.
                right = min(left + TILE_SIZE - 1, SCREEN_WIDTH - 1)
                bottom = min(top + TILE_SIZE - 1, SCREEN_HEIGHT - 1)
                edges = (
                    (Direction.UP, (left, top), (right, top)),
                    (Direction.RIGHT, (right, top), (right, bottom)),
                    (Direction.DOWN, (left, bottom), (right, bottom)),
                    (Direction.LEFT, (left, top), (left, bottom)),
                )
                for direction, start, end in edges:
                    if maze.tile_type(tile.step(direction)) is TileType.WALL:
                        for layer, wall_color in layers:
                            pygame.draw.line(layer, wall_color, start, end)

                if tile_type is TileType.DOOR:
                    for layer, _ in layers:
                        layer.fill(
                            colors["door"],
                            (left, tile.center.y - _DOOR_HEIGHT // 2, TILE_SIZE, _DOOR_HEIGHT),
                        )

    def set_flashing(self, enabled: bool) -> None:
        """Start flashing from the bright phase or restore the normal palette."""
        if self._flashing != enabled:
            self._flashing = enabled
            self._flash_tick = 0

    def update(self) -> None:
        """Advance the wall flash by one simulation tick when enabled."""
        if self._flashing:
            self._flash_tick += 1

    def draw(self, surface: pygame.Surface) -> None:
        """Blit the static maze for the current wall palette."""
        bright = self._flashing and self._flash_tick // _FLASH_PHASE_TICKS % 2 == 0
        surface.blit(self._bright if bright else self._normal, (0, 0))


class PelletView:
    """Draw the pellets currently present in a live field."""

    def __init__(self, pellets: PelletField, theme: Theme) -> None:
        self._pellets = pellets
        self._color = theme.colors["pellet"]
        self._energizer = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        pygame.draw.circle(
            self._energizer, self._color, (TILE_SIZE // 2, TILE_SIZE // 2), _ENERGIZER_RADIUS
        )

    def draw(self, surface: pygame.Surface, tick: int) -> None:
        """Draw dots and show energizers on alternate blink phases."""
        energizers_visible = tick // ENERGIZER_BLINK_TICKS % 2 == 0
        for tile, kind in self._pellets:
            # Centre on the visual tile, not on the actor centre point.
            left, top = tile.col * TILE_SIZE, tile.row * TILE_SIZE
            if kind is PelletKind.DOT:
                offset = (TILE_SIZE - _DOT_SIZE) // 2
                surface.fill(self._color, (left + offset, top + offset, _DOT_SIZE, _DOT_SIZE))
            elif energizers_visible:
                surface.blit(self._energizer, (left, top))

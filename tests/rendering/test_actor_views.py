import pygame

from pacman.config.constants import (
    PLAYER_START,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SPRITE_ANCHOR_X,
    SPRITE_ANCHOR_Y,
    SPRITE_SIZE,
)
from pacman.core.intent import NO_INTENT
from pacman.domain.maze import Maze
from pacman.domain.world import World
from pacman.rendering.actor_views import PlayerView
from pacman.resources.theme import DEFAULT_THEME, ThemeLoader

_WALLS = "#" * 28
_ANIMATION_TICKS = 12


def _world(start_row: str) -> World:
    # The player starts on tile (13, 26) facing left (MECHANICS 1.2).
    return World(Maze.from_rows((_WALLS, start_row, _WALLS), row_offset=25))


def _drawn(view: PlayerView) -> pygame.Surface:
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    view.draw(surface)
    return surface


def _advance(world: World, view: PlayerView) -> None:
    for _ in range(_ANIMATION_TICKS):
        world.step(NO_INTENT)
        view.update()


def test_player_view_draws_anchored_on_the_player_center() -> None:
    # ASSETS 3.2: 16 x 16 sprite, top-left at (x - 7, y - 8).
    view = PlayerView(_world(_WALLS).player, ThemeLoader.load(DEFAULT_THEME))

    bounds = _drawn(view).get_bounding_rect()

    sprite = pygame.Rect(
        PLAYER_START.x - SPRITE_ANCHOR_X, PLAYER_START.y - SPRITE_ANCHOR_Y, SPRITE_SIZE, SPRITE_SIZE
    )
    assert bounds.width > 0
    assert sprite.contains(bounds)


def test_player_view_holds_its_frame_while_blocked() -> None:
    # The start tile is boxed in: the player stops at its center (MECHANICS 4.2).
    world = _world("#" * 13 + " " + "#" * 14)
    view = PlayerView(world.player, ThemeLoader.load(DEFAULT_THEME))
    _advance(world, view)
    before = pygame.image.tobytes(_drawn(view), "RGBA")

    _advance(world, view)

    assert pygame.image.tobytes(_drawn(view), "RGBA") == before


def test_player_view_animates_while_moving() -> None:
    world = _world("#" + " " * 26 + "#")
    view = PlayerView(world.player, ThemeLoader.load(DEFAULT_THEME))
    first_frame = pygame.image.tobytes(_drawn(view), "RGBA")

    _advance(world, view)
    view_frame = pygame.image.tobytes(_drawn(view), "RGBA")

    assert view_frame != first_frame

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
from pacman.domain.enums import GhostId
from pacman.domain.maze import Maze
from pacman.domain.world import World
from pacman.rendering.actor_views import GhostView, PlayerView
from pacman.resources.theme import DEFAULT_THEME, ThemeLoader

_WALLS = "#" * 28
_ANIMATION_TICKS = 12


def _world(start_row: str) -> World:
    # The player starts on tile (13, 26) facing left (MECHANICS 1.2).
    return World(Maze.from_rows((_WALLS, start_row, _WALLS), row_offset=25))


def _drawn(view: PlayerView | GhostView) -> pygame.Surface:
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


def test_ghost_view_draws_each_ghost_anchored_and_animated() -> None:
    # ASSETS 3.1 ghost.<id>.move.<dir>, ASSETS 3.2 anchor.
    theme = ThemeLoader.load(DEFAULT_THEME)
    world = World(Maze.classic())
    views = {
        ghost_id: GhostView(ghost_id, ghost, theme) for ghost_id, ghost in world.ghosts.items()
    }
    first = {ghost_id: _drawn(view) for ghost_id, view in views.items()}

    for ghost_id, surface in first.items():
        position = world.ghosts[ghost_id].position
        sprite = pygame.Rect(
            position.x - SPRITE_ANCHOR_X, position.y - SPRITE_ANCHOR_Y, SPRITE_SIZE, SPRITE_SIZE
        )
        bounds = surface.get_bounding_rect()
        assert bounds.width > 0
        assert sprite.contains(bounds)
    images = {pygame.image.tobytes(surface, "RGBA") for surface in first.values()}
    assert len(images) == len(GhostId)


def test_ghost_view_changes_frame_as_the_ghost_moves() -> None:
    theme = ThemeLoader.load(DEFAULT_THEME)
    world = World(Maze.classic())
    ghost = world.ghosts[GhostId.CHASER]
    view = GhostView(GhostId.CHASER, ghost, theme)
    before = pygame.image.tobytes(_drawn(view), "RGBA")

    for _ in range(_ANIMATION_TICKS):
        world.step(NO_INTENT)
        view.update()

    assert pygame.image.tobytes(_drawn(view), "RGBA") != before

import pygame

from pacman.config.constants import PLAYER_START, TILE_SIZE
from pacman.core.direction import Direction
from pacman.domain.enums import GhostId
from pacman.domain.events import PelletEaten
from pacman.rendering.screen import VirtualScreen
from pacman.resources.theme import DEFAULT_THEME, ThemeLoader
from pacman.scenes.play_scene import PlayScene


def test_keys_steer_the_player_and_eaten_pellets_reach_the_bus() -> None:
    scene = PlayScene(ThemeLoader.load(DEFAULT_THEME))
    eaten: list[PelletEaten] = []
    scene.bus.subscribe(PelletEaten, eaten.append)

    scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d))
    for _ in range(3 * TILE_SIZE):
        scene.update()

    assert scene.world.player.direction is Direction.RIGHT
    assert scene.world.player.position.x > PLAYER_START.x
    assert eaten
    assert scene.world.score == sum(event.points for event in eaten)


def test_score_is_drawn_top_left() -> None:
    # T303: the score is drawn on row 1, ending at column 6.
    theme = ThemeLoader.load(DEFAULT_THEME)
    scene = PlayScene(theme)
    surface = VirtualScreen().surface

    scene.draw(surface)

    score_area = surface.subsurface((0, TILE_SIZE, 7 * TILE_SIZE, TILE_SIZE))
    colors = {score_area.get_at((x, y))[:3] for x in range(56) for y in range(8)}
    assert theme.colors["text"] in colors


def test_f1_toggles_the_debug_overlay() -> None:
    scene = PlayScene(ThemeLoader.load(DEFAULT_THEME))

    scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F1))
    scene.update()
    shown = scene.debug_overlay.visible
    scene.update()
    still_shown = scene.debug_overlay.visible
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F1))
    scene.update()

    assert (shown, still_shown, scene.debug_overlay.visible) == (True, True, False)


def test_ghosts_are_drawn_at_the_exit_point() -> None:
    theme = ThemeLoader.load(DEFAULT_THEME)
    scene = PlayScene(theme)
    surface = VirtualScreen().surface

    scene.draw(surface)

    exit_point = scene.world.ghosts[GhostId.SHY].position
    assert surface.get_at((exit_point.x, exit_point.y))[:3] != theme.colors["background"]

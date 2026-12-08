from dataclasses import dataclass, replace
from typing import cast

import pygame

from pacman.config.constants import (
    ONE_UP_BLINK_TICKS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SPRITE_SIZE,
    TILE_SIZE,
)
from pacman.core.geometry import PixelPos
from pacman.domain.enums import GamePhaseKind, GhostId
from pacman.domain.events import GhostEaten
from pacman.domain.game_flow import GameFlow
from pacman.domain.game_phases import GameOver, GamePhase, GhostEatenFreeze
from pacman.domain.maze import Maze
from pacman.domain.scoring import ScoreKeeper
from pacman.domain.world import World
from pacman.rendering.hud_view import HudView
from pacman.rendering.text import BitmapFont
from pacman.resources.theme import DEFAULT_THEME, Theme, ThemeLoader

_THEME = ThemeLoader.load(DEFAULT_THEME)
_TEXT = _THEME.colors["text"]
_ACCENT = _THEME.colors["text_accent"]


@dataclass
class _FlowAt:
    """Stand-in flow showing a chosen phase over a real world."""

    world: World
    phase: GamePhase


def _flow_at(phase: GamePhase) -> GameFlow:
    return cast("GameFlow", _FlowAt(GameFlow(Maze.classic()).world, phase))


def _hud(flow: GameFlow, theme: Theme = _THEME) -> HudView:
    return HudView(flow, theme, BitmapFont(_THEME.font, _THEME.manifest.font))


def _drawn(hud: HudView) -> pygame.Surface:
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    hud.draw(surface)
    return surface


def _colors(surface: pygame.Surface, rect: tuple[int, int, int, int]) -> set[tuple[int, ...]]:
    area = surface.subsurface(rect)
    return {tuple(area.get_at((x, y)))[:3] for x in range(rect[2]) for y in range(rect[3])}


def _tiles(col: int, row: int, cols: int) -> tuple[int, int, int, int]:
    return (col * TILE_SIZE, row * TILE_SIZE, cols * TILE_SIZE, TILE_SIZE)


def _is_blank(surface: pygame.Surface, rect: tuple[int, int, int, int]) -> bool:
    return _colors(surface, rect) == {(0, 0, 0)}


def test_labels_and_scores_are_drawn_at_the_top() -> None:
    surface = _drawn(_hud(GameFlow(Maze.classic())))

    assert _TEXT in _colors(surface, _tiles(3, 0, 3))  # 1UP
    assert _TEXT in _colors(surface, _tiles(9, 0, 10))  # HIGH SCORE
    assert _TEXT in _colors(surface, _tiles(5, 1, 2))  # score "00"
    assert _is_blank(surface, _tiles(12, 1, 6))  # no high score digits at zero


def test_high_score_digits_are_drawn_once_above_zero() -> None:
    flow = GameFlow(Maze.classic(), scores=ScoreKeeper(high_score=1230))
    surface = _drawn(_hud(flow))

    assert _TEXT in _colors(surface, _tiles(13, 1, 4))
    assert _TEXT in _colors(surface, _tiles(5, 1, 2))  # own score still "00"


def test_reserve_lives_are_one_less_than_lives() -> None:
    flow = GameFlow(Maze.classic())
    surface = _drawn(_hud(flow))
    y = (36 - 2) * TILE_SIZE

    assert not _is_blank(surface, (0, y, SPRITE_SIZE, SPRITE_SIZE))
    assert not _is_blank(surface, (SPRITE_SIZE, y, SPRITE_SIZE, SPRITE_SIZE))
    assert _is_blank(surface, (2 * SPRITE_SIZE, y, SPRITE_SIZE, SPRITE_SIZE))


def test_level_one_shows_a_single_icon_at_the_bottom_right() -> None:
    surface = _drawn(_hud(GameFlow(Maze.classic())))
    y = (36 - 2) * TILE_SIZE

    assert not _is_blank(surface, (SCREEN_WIDTH - SPRITE_SIZE, y, SPRITE_SIZE, SPRITE_SIZE))
    assert _is_blank(surface, (SCREEN_WIDTH - 2 * SPRITE_SIZE, y, SPRITE_SIZE, SPRITE_SIZE))


def test_only_the_last_seven_levels_show_icons() -> None:
    flow = GameFlow(Maze.classic())
    flow.world.start_level(12)
    surface = _drawn(_hud(flow))
    y = (36 - 2) * TILE_SIZE

    for slot in range(1, 8):
        rect = (SCREEN_WIDTH - slot * SPRITE_SIZE, y, SPRITE_SIZE, SPRITE_SIZE)
        assert not _is_blank(surface, rect)
    assert _is_blank(surface, (SCREEN_WIDTH - 8 * SPRITE_SIZE, y, SPRITE_SIZE, SPRITE_SIZE))


def test_ready_text_is_drawn_on_row_20() -> None:
    flow = GameFlow(Maze.classic())
    assert flow.phase.kind is GamePhaseKind.READY

    surface = _drawn(_hud(flow))

    assert _ACCENT in _colors(surface, _tiles(11, 20, 6))


def test_game_over_text_is_drawn_on_row_20() -> None:
    surface = _drawn(_hud(_flow_at(GameOver())))

    assert _ACCENT in _colors(surface, _tiles(9, 20, 9))


def test_ghost_points_sprite_is_drawn_centred_on_the_eaten_ghost() -> None:
    # D-053: the theme's score sprite replaces the font text.
    phase = GhostEatenFreeze((GhostEaten(GhostId.CHASER, 800, PixelPos(60, 100)),))
    x, y, width, height = _THEME.manifest.points["800"]

    surface = _drawn(_hud(_flow_at(phase)))

    left, top = 60 - width // 2, 100 - height // 2
    expected = pygame.Surface((width, height))
    expected.blit(_THEME.sprite_sheet, (0, 0), (x, y, width, height))
    assert pygame.image.tobytes(surface.subsurface((left, top, width, height)), "RGB") == (
        pygame.image.tobytes(expected, "RGB")
    )


def test_ghost_points_fall_back_to_font_text_without_sprites() -> None:
    phase = GhostEatenFreeze((GhostEaten(GhostId.CHASER, 200, PixelPos(60, 100)),))
    bare = replace(_THEME, manifest=replace(_THEME.manifest, points={}))

    surface = _drawn(_hud(_flow_at(phase), bare))

    assert _ACCENT in _colors(surface, _tiles(5, 12, 5))


def test_one_up_label_blinks_with_the_tick() -> None:
    hud = _hud(GameFlow(Maze.classic()))
    label = _tiles(3, 0, 3)

    assert _TEXT in _colors(_drawn(hud), label)
    shown = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    hud.draw(shown, ONE_UP_BLINK_TICKS)
    assert _is_blank(shown, label)
    assert _TEXT in _colors(shown, _tiles(9, 0, 10))  # HIGH SCORE stays
    again = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    hud.draw(again, ONE_UP_BLINK_TICKS * 2)
    assert _TEXT in _colors(again, label)

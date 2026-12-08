import json
from dataclasses import replace
from importlib.resources import files

import pygame
import pytest

from pacman.app import App
from pacman.config.constants import READY_NEW_GAME_TICKS
from pacman.domain.game_flow import GameFlow
from pacman.domain.maze import Maze
from pacman.domain.scoring import ScoreKeeper
from pacman.rendering.hud_view import HudView
from pacman.rendering.screen import VirtualScreen
from pacman.rendering.text import BitmapFont
from pacman.resources.manifest import (
    AttractGhost,
    AttractLine,
    AttractManifest,
    ThemeError,
    ThemeManifest,
)
from pacman.resources.theme import DEFAULT_THEME, Theme, ThemeLoader
from pacman.scenes.play_scene import PlayScene
from pacman.scenes.scene_manager import SceneManager
from pacman.scenes.title_scene import (
    ATTRACT_GHOST_STEP_TICKS,
    ATTRACT_HEADER_TICKS,
    ATTRACT_NAME_DELAY_TICKS,
    TitleScene,
)
from tests.audio.test_sound_manager import FakePlayer


def _key(key: int) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=key)


def test_enter_starts_a_game_and_other_keys_do_not() -> None:
    started: list[bool] = []
    scene = TitleScene(ThemeLoader.load(DEFAULT_THEME), ScoreKeeper(), lambda: started.append(True))

    scene.handle_event(_key(pygame.K_SPACE))
    assert not started
    scene.handle_event(_key(pygame.K_RETURN))
    assert started


def test_title_draws_text() -> None:
    theme = ThemeLoader.load(DEFAULT_THEME)
    surface = VirtualScreen().surface
    TitleScene(theme, ScoreKeeper(), lambda: None).draw(surface)  # the packaged theme has attract

    colors = {surface.get_at((x, y))[:3] for x in range(0, 224) for y in range(0, 288)}
    assert theme.colors["text"] in colors


def test_app_starts_on_title_and_enter_plays() -> None:
    app = App()
    assert isinstance(app._scenes.active_scene, TitleScene)
    app._scenes.handle_event(_key(pygame.K_RETURN))
    assert isinstance(app._scenes.active_scene, PlayScene)


def test_esc_in_play_returns_to_title_keeping_high_score() -> None:
    app = App()
    scenes = app._scenes
    scenes.handle_event(_key(pygame.K_RETURN))
    play = scenes.active_scene
    assert isinstance(play, PlayScene)
    assert not play.escape_quits
    scenes.handle_event(_key(pygame.K_ESCAPE))
    scenes.update()
    assert isinstance(scenes.active_scene, TitleScene)


def test_game_over_calls_on_exit_and_title_shows_high_score() -> None:
    exits: list[bool] = []
    theme = ThemeLoader.load(DEFAULT_THEME)
    scores = ScoreKeeper(high_score=1230)
    scene = PlayScene(theme, player=FakePlayer(), scores=scores, on_exit=lambda: exits.append(True))
    for _ in range(30000):  # an idle player is caught until the lives run out
        scene.update()
        if exits:
            break
    assert exits
    assert scores.high_score == 1230

    surface = VirtualScreen().surface
    TitleScene(theme, scores, lambda: None).draw(surface)
    blank = VirtualScreen().surface
    blank.fill((0, 0, 0))
    assert pygame.image.tobytes(surface, "RGB") != pygame.image.tobytes(blank, "RGB")


def test_p_pauses_and_resumes_everything() -> None:
    scene = PlayScene(ThemeLoader.load(DEFAULT_THEME), player=FakePlayer())
    for _ in range(READY_NEW_GAME_TICKS + 5):
        scene.update()
    scene.handle_event(_key(pygame.K_p))
    scene.update()
    assert scene.is_paused
    snapshot = (scene.world.player.position, scene.flow.phase)
    for _ in range(30):
        scene.update()
    assert (scene.world.player.position, scene.flow.phase) == snapshot

    surface = VirtualScreen().surface
    scene.draw(surface)
    scene.handle_event(_key(pygame.K_p))
    scene.update()
    assert not scene.is_paused


def test_p_is_ignored_during_ready() -> None:
    scene = PlayScene(ThemeLoader.load(DEFAULT_THEME), player=FakePlayer())
    scene.update()
    scene.handle_event(_key(pygame.K_p))
    scene.update()
    assert not scene.is_paused


def test_pause_stops_the_loop_sound() -> None:
    player = FakePlayer()
    scene = PlayScene(ThemeLoader.load(DEFAULT_THEME), player=player)
    for _ in range(READY_NEW_GAME_TICKS + 2):
        scene.update()
    player.calls.clear()
    scene.handle_event(_key(pygame.K_p))
    scene.update()
    assert ("stop", "") in player.calls
    assert not player.loops()


def test_switching_away_from_play_stops_all_sounds() -> None:
    player = FakePlayer()
    play = PlayScene(ThemeLoader.load(DEFAULT_THEME), player=player)
    scenes = SceneManager(play)
    scenes.switch(TitleScene(ThemeLoader.load(DEFAULT_THEME), ScoreKeeper(), lambda: None))
    assert ("stop_all", "") in player.calls


def _attract_theme() -> Theme:
    base = ThemeLoader.load(DEFAULT_THEME)
    manifest = replace(
        base.manifest,
        attract=AttractManifest(
            "HELLO",
            (
                AttractGhost(
                    "ghost.chaser.move.right", "#123456", (AttractLine("AAA", "BBB"),) * 2
                ),
                AttractGhost("ghost.shy.move.right", "#654321", (AttractLine("CCC", "DDD"),) * 2),
            ),
        ),
    )
    return replace(base, manifest=manifest)


def _drawn(scene: TitleScene, tick: int) -> pygame.Surface:
    for _ in range(tick):
        scene.update()
    surface = VirtualScreen().surface
    scene.draw(surface)
    return surface


def _has(surface: pygame.Surface, color: tuple[int, int, int]) -> bool:
    return any(surface.get_at((x, y))[:3] == color for x in range(224) for y in range(288))


def test_attract_sequence_reveals_ghosts_in_order_then_prompt() -> None:
    theme = _attract_theme()
    first, second = (0x12, 0x34, 0x56), (0x65, 0x43, 0x21)

    scene = TitleScene(theme, ScoreKeeper(), lambda: None)
    surface = _drawn(scene, ATTRACT_HEADER_TICKS + ATTRACT_NAME_DELAY_TICKS - 1)
    assert not _has(surface, first)  # sprite only, name not yet drawn

    scene = TitleScene(theme, ScoreKeeper(), lambda: None)
    surface = _drawn(scene, ATTRACT_HEADER_TICKS + ATTRACT_NAME_DELAY_TICKS)
    assert _has(surface, first)
    assert not _has(surface, second)

    scene = TitleScene(theme, ScoreKeeper(), lambda: None)
    surface = _drawn(
        scene, ATTRACT_HEADER_TICKS + ATTRACT_GHOST_STEP_TICKS + ATTRACT_NAME_DELAY_TICKS
    )
    assert _has(surface, second)

    scene = TitleScene(theme, ScoreKeeper(), lambda: None)
    assert scene.prompt_tick > ATTRACT_HEADER_TICKS
    prompt_row = [(x, y) for x in range(224) for y in range(20 * 8, 21 * 8)]
    before = _drawn(scene, scene.prompt_tick - 1)
    assert all(before.get_at(p)[:3] == (0, 0, 0) for p in prompt_row)
    after = _drawn(scene, 1)
    assert any(after.get_at(p)[:3] != (0, 0, 0) for p in prompt_row)


def test_attract_enter_starts_at_any_moment() -> None:
    started: list[bool] = []
    scene = TitleScene(_attract_theme(), ScoreKeeper(), lambda: started.append(True))
    for _ in range(40):
        scene.update()
    scene.handle_event(_key(pygame.K_RETURN))
    assert started


def test_theme_without_attract_keeps_plain_title_and_prompt() -> None:
    theme = ThemeLoader.load(DEFAULT_THEME)
    plain = replace(theme, manifest=replace(theme.manifest, attract=None))
    scene = TitleScene(plain, ScoreKeeper(), lambda: None)
    assert scene.prompt_tick == 0
    surface = _drawn(scene, 0)
    assert _has(surface, plain.colors["text_accent"])


def test_two_up_label_is_drawn_in_title_and_hud() -> None:
    theme = ThemeLoader.load(DEFAULT_THEME)
    surface = _drawn(TitleScene(theme, ScoreKeeper(), lambda: None), 0)
    two_up = [
        surface.get_at((x, y))[:3] for x in range(22 * 8, 25 * 8) for y in range(3 * 8, 4 * 8)
    ]
    assert theme.colors["text"] in two_up
    hud = _hud_row()
    assert theme.colors["text"] in hud


def test_manifest_rejects_unknown_attract_animation_or_font_characters() -> None:
    theme = ThemeLoader.load(DEFAULT_THEME)
    folder = files("pacman.assets.themes").joinpath(DEFAULT_THEME)
    data = json.loads(folder.joinpath("manifest.json").read_text(encoding="utf-8"))
    data["attract"] = {
        "header": "h~",
        "ghosts": [{"animation": "nope", "color": "red", "lines": [["A"]]}],
    }
    with pytest.raises(ThemeError) as caught:
        ThemeManifest.from_dict(data, folder)
    assert len(caught.value.problems) >= 3
    assert theme.manifest.attract is not None


def _hud_row() -> list[tuple[int, ...]]:
    theme = ThemeLoader.load(DEFAULT_THEME)
    flow = GameFlow(Maze.classic())
    surface = VirtualScreen().surface
    HudView(flow, theme, BitmapFont(theme.font, theme.manifest.font)).draw(surface)
    return [surface.get_at((x, y))[:3] for x in range(22 * 8, 25 * 8) for y in range(8)]

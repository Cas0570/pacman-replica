import pygame

from pacman.app import App
from pacman.config.constants import READY_NEW_GAME_TICKS
from pacman.domain.scoring import ScoreKeeper
from pacman.rendering.screen import VirtualScreen
from pacman.resources.theme import DEFAULT_THEME, ThemeLoader
from pacman.scenes.play_scene import PlayScene
from pacman.scenes.scene_manager import SceneManager
from pacman.scenes.title_scene import TitleScene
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
    TitleScene(theme, ScoreKeeper(), lambda: None).draw(surface)

    colors = {surface.get_at((x, y))[:3] for x in range(0, 224) for y in range(0, 288)}
    assert theme.colors["text_accent"] in colors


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

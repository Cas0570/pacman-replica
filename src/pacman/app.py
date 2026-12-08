import argparse
import contextlib
import logging
import warnings
from collections.abc import Callable, Sequence
from enum import Enum
from pathlib import Path

import pygame

from pacman.config.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from pacman.config.settings import DEFAULT_THEME_NAME, Settings, load_settings, save_settings
from pacman.core.fixed_step import FixedStepper
from pacman.core.rng import GameRng
from pacman.core.timer import TICKS_PER_SECOND
from pacman.domain.scoring import ScoreKeeper
from pacman.rendering.screen import MAX_SCALE, VirtualScreen
from pacman.resources.manifest import ThemeError
from pacman.resources.theme import Theme, ThemeLoader, ThemeNotFoundError
from pacman.scenes.coming_soon_scene import ComingSoonScene
from pacman.scenes.maze_preview_scene import MazePreviewScene
from pacman.scenes.menu_scene import (
    BUTTON_LEAVE,
    BUTTON_REPLAY,
    BUTTON_SETTINGS,
    BUTTON_START,
    Button,
    MenuScene,
)
from pacman.scenes.play_scene import PlayScene
from pacman.scenes.scene import Scene
from pacman.scenes.scene_manager import SceneManager
from pacman.scenes.test_pattern_scene import TestPatternScene
from pacman.scenes.title_scene import TitleScene

_DEFAULT_SEED = 0
_MILLISECONDS_PER_SECOND = 1000
_MOUSE_EVENTS = (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP)

_LOG = logging.getLogger(__name__)


class MenuScreen(Enum):
    """The screens behind menu buttons that other tasks supply (T714, T715)."""

    SETTINGS = BUTTON_SETTINGS
    REPLAY = BUTTON_REPLAY


class App:
    """Run the active scene in a window or render a headless capture."""

    def __init__(
        self,
        scale: int | None = None,
        seed: int = _DEFAULT_SEED,
        theme: str | None = None,
        *,
        settings: Settings | None = None,
        settings_path: Path | None = None,
        fullscreen: bool | None = None,
        maze_preview: bool = False,
        test_pattern: bool = False,
        audio: bool = False,
    ) -> None:
        self._settings = load_settings(settings_path) if settings is None else settings
        self._settings_path = settings_path
        run_settings = self._settings.with_overrides(
            scale=scale, theme=theme, fullscreen=fullscreen
        )
        theme = run_settings.theme
        self._fullscreen = run_settings.fullscreen
        if audio:
            # Without an audio device the theme loads no sounds and the game stays silent.
            with contextlib.suppress(pygame.error):
                pygame.mixer.init()
        self._theme: Theme | None = None
        try:
            self._theme = ThemeLoader.load(theme)
        except ThemeNotFoundError:
            # T202 supplies the default assets. The diagnostic scene works before then.
            if theme != DEFAULT_THEME_NAME:
                # D-050: a missing (e.g. local gitignored) theme falls back to the default.
                _LOG.warning("Theme %r was not found; using %r", theme, DEFAULT_THEME_NAME)
                self._theme = ThemeLoader.load(DEFAULT_THEME_NAME)
            elif maze_preview:
                raise
        self._scores = ScoreKeeper()
        self._scale = min(run_settings.scale, MAX_SCALE)
        self._screen = VirtualScreen()
        scene: Scene
        if test_pattern or self._theme is None:
            scene = TestPatternScene(GameRng(seed))
        elif maze_preview:
            scene = MazePreviewScene(self._theme)
        else:
            scene = self._menu_scene(self._theme)
        self._scenes = SceneManager(scene)
        self._quit_requested = False
        # Interim screens (D-061): T714 and T715 replace these with ``set_screen_factory``.
        self._screen_factories: dict[MenuScreen, Callable[[Theme], Scene]] = {
            kind: self._coming_soon_factory(kind) for kind in MenuScreen
        }

    def set_screen_factory(self, kind: MenuScreen, factory: Callable[[Theme], Scene]) -> None:
        """Use ``factory`` to build the scene the menu button of ``kind`` opens."""
        self._screen_factories[kind] = factory

    def _coming_soon_factory(self, kind: MenuScreen) -> Callable[[Theme], Scene]:
        return lambda theme: ComingSoonScene(theme, kind.value, lambda: self._show_menu(theme))

    def _menu_scene(self, theme: Theme) -> MenuScene:
        return MenuScene(
            theme,
            (
                Button(BUTTON_START, lambda: self._show_title(theme)),
                Button(BUTTON_SETTINGS, lambda: self._open(MenuScreen.SETTINGS, theme)),
                Button(BUTTON_REPLAY, lambda: self._open(MenuScreen.REPLAY, theme)),
                Button(BUTTON_LEAVE, self._request_quit),
            ),
        )

    def _open(self, kind: MenuScreen, theme: Theme) -> None:
        self._scenes.switch(self._screen_factories[kind](theme))

    def _show_menu(self, theme: Theme) -> None:
        self._scenes.switch(self._menu_scene(theme))

    def _request_quit(self) -> None:
        self._quit_requested = True

    def _title_scene(self, theme: Theme) -> TitleScene:
        return TitleScene(
            theme,
            self._scores,
            lambda: self._start_game(theme),
            lambda: self._show_menu(theme),
        )

    def _start_game(self, theme: Theme) -> None:
        self._scores.new_game()
        self._scenes.switch(
            PlayScene(
                theme,
                volume=self._settings.volume,
                scores=self._scores,
                on_exit=lambda: self._show_title(theme),
                key_bindings=self._settings.key_bindings,
            )
        )

    def _show_title(self, theme: Theme) -> None:
        self._scenes.switch(self._title_scene(theme))

    @property
    def theme(self) -> Theme | None:
        """Return the selected theme once its assets are available."""
        return self._theme

    def run(self) -> None:
        """Open a resizable window and run until a quit event or the Leave game button."""
        pygame.display.init()
        try:
            window = self._open_window()
            pygame.display.set_caption("Pac-Man")
            clock = pygame.time.Clock()
            stepper = FixedStepper()
            elapsed_ms = 0
            while True:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                        window = self._toggle_fullscreen()
                        continue
                    self._scenes.handle_event(self._to_logical(event, window))
                    if self._quit_requested:
                        return
                for _ in range(stepper.advance(elapsed_ms / _MILLISECONDS_PER_SECOND)):
                    self._scenes.update()
                self._scenes.draw(self._screen.surface)
                self._screen.present(window)
                pygame.display.flip()
                elapsed_ms = clock.tick(TICKS_PER_SECOND)
        finally:
            pygame.display.quit()

    def _to_logical(self, event: pygame.event.Event, window: pygame.Surface) -> pygame.event.Event:
        """Return mouse events with ``pos`` in logical screen pixels (others unchanged)."""
        if event.type not in _MOUSE_EVENTS:
            return event
        viewport = self._screen.viewport(window.get_size())
        if not viewport.width:
            return event
        scale = viewport.width // SCREEN_WIDTH
        x, y = event.pos
        data = {**event.dict, "pos": ((x - viewport.x) // scale, (y - viewport.y) // scale)}
        return pygame.event.Event(event.type, data)

    def _toggle_fullscreen(self) -> pygame.Surface:
        self._fullscreen = not self._fullscreen
        # The toggle is a saved preference; CLI overrides of other options are not.
        self._settings = self._settings.with_overrides(fullscreen=self._fullscreen)
        save_settings(self._settings, self._settings_path)
        return self._open_window()

    def _open_window(self) -> pygame.Surface:
        if self._fullscreen:
            # Size (0, 0) uses the desktop resolution; the canvas is letterboxed.
            return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        requested_size = (SCREEN_WIDTH * self._scale, SCREEN_HEIGHT * self._scale)
        with warnings.catch_warnings():
            # The window manager knows the usable area, including panels and decorations.
            warnings.filterwarnings(
                "ignore",
                message=r"^Requested window was forcibly resized by the OS\.",
                category=RuntimeWarning,
            )
            window = pygame.display.set_mode(requested_size, pygame.RESIZABLE)
            actual_size = window.get_size()
            if actual_size != requested_size:
                viewport = self._screen.viewport(actual_size)
                if viewport.width and viewport.size != actual_size:
                    window = pygame.display.set_mode(viewport.size, pygame.RESIZABLE)
        return window

    def screenshot(self, path: Path, ticks: int) -> None:
        """Advance exactly the requested ticks and save the native canvas as PNG."""
        for _ in range(ticks):
            self._scenes.update()
        self._scenes.draw(self._screen.surface)
        with path.open("wb") as output:
            pygame.image.save(self._screen.surface, output, "capture.png")


def main(argv: Sequence[str] | None = None) -> int:
    """Parse CLI options and run the requested display mode."""
    parser = argparse.ArgumentParser(description="Run the game or capture a headless frame.")
    parser.add_argument(
        "--scale", type=int, help=f"initial window scale (max {MAX_SCALE}); default: saved setting"
    )
    parser.add_argument("--seed", type=int, default=_DEFAULT_SEED, help="random seed")
    parser.add_argument("--theme", help="packaged presentation theme; default: saved setting")
    parser.add_argument(
        "--fullscreen",
        action=argparse.BooleanOptionalAction,
        help="start fullscreen or windowed; default: saved setting (F11 toggles)",
    )
    parser.add_argument(
        "--maze-preview",
        action="store_true",
        help="show the maze renderer (Space flashes the walls)",
    )
    parser.add_argument(
        "--test-pattern", action="store_true", help="show the seeded display test pattern"
    )
    parser.add_argument("--screenshot", type=Path, help="save a native-resolution PNG to this path")
    parser.add_argument("--ticks", type=int, help="simulation ticks before capturing")
    args = parser.parse_args(argv)
    if args.scale is not None and args.scale < 1:
        parser.error("--scale must be a positive integer")
    if (args.screenshot is None) != (args.ticks is None):
        parser.error("--screenshot and --ticks must be supplied together")
    if args.ticks is not None and args.ticks < 0:
        parser.error("--ticks must be non-negative")

    try:
        app = App(
            scale=args.scale,
            seed=args.seed,
            theme=args.theme,
            fullscreen=args.fullscreen,
            maze_preview=args.maze_preview,
            test_pattern=args.test_pattern,
            audio=args.screenshot is None,
        )
    except ThemeError as exc:
        parser.error(str(exc))
    if args.screenshot is None:
        app.run()
    else:
        app.screenshot(args.screenshot, args.ticks)
    return 0

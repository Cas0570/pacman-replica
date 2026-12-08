import argparse
import contextlib
import warnings
from collections.abc import Sequence
from pathlib import Path

import pygame

from pacman.config.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from pacman.core.fixed_step import FixedStepper
from pacman.core.rng import GameRng
from pacman.core.timer import TICKS_PER_SECOND
from pacman.domain.scoring import ScoreKeeper
from pacman.rendering.screen import MAX_SCALE, VirtualScreen
from pacman.resources.manifest import ThemeError
from pacman.resources.theme import DEFAULT_THEME, Theme, ThemeLoader, ThemeNotFoundError
from pacman.scenes.maze_preview_scene import MazePreviewScene
from pacman.scenes.play_scene import PlayScene
from pacman.scenes.scene import Scene
from pacman.scenes.scene_manager import SceneManager
from pacman.scenes.test_pattern_scene import TestPatternScene
from pacman.scenes.title_scene import TitleScene

_DEFAULT_SCALE = 3
_DEFAULT_SEED = 0
_MILLISECONDS_PER_SECOND = 1000


class App:
    """Run the active scene in a window or render a headless capture."""

    def __init__(
        self,
        scale: int = _DEFAULT_SCALE,
        seed: int = _DEFAULT_SEED,
        theme: str = DEFAULT_THEME,
        *,
        maze_preview: bool = False,
        test_pattern: bool = False,
        audio: bool = False,
    ) -> None:
        if audio:
            # Without an audio device the theme loads no sounds and the game stays silent.
            with contextlib.suppress(pygame.error):
                pygame.mixer.init()
        self._theme: Theme | None = None
        try:
            self._theme = ThemeLoader.load(theme)
        except ThemeNotFoundError:
            # T202 supplies the default assets. The diagnostic scene works before then.
            if theme != DEFAULT_THEME or maze_preview:
                raise
        self._scores = ScoreKeeper()
        self._scale = min(scale, MAX_SCALE)
        self._screen = VirtualScreen()
        scene: Scene
        if test_pattern or self._theme is None:
            scene = TestPatternScene(GameRng(seed))
        elif maze_preview:
            scene = MazePreviewScene(self._theme)
        else:
            scene = self._title_scene(self._theme)
        self._scenes = SceneManager(scene)

    def _title_scene(self, theme: Theme) -> TitleScene:
        return TitleScene(theme, self._scores, lambda: self._start_game(theme))

    def _start_game(self, theme: Theme) -> None:
        self._scores.new_game()
        self._scenes.switch(
            PlayScene(theme, scores=self._scores, on_exit=lambda: self._show_title(theme))
        )

    def _show_title(self, theme: Theme) -> None:
        self._scenes.switch(self._title_scene(theme))

    @property
    def theme(self) -> Theme | None:
        """Return the selected theme once its assets are available."""
        return self._theme

    def run(self) -> None:
        """Open a resizable window and run until Escape or a quit event."""
        pygame.display.init()
        try:
            window = self._open_window()
            pygame.display.set_caption("Pac-Man")
            clock = pygame.time.Clock()
            stepper = FixedStepper()
            elapsed_ms = 0
            while True:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT or (
                        event.type == pygame.KEYDOWN
                        and event.key == pygame.K_ESCAPE
                        and self._scenes.active_scene.escape_quits
                    ):
                        return
                    self._scenes.handle_event(event)
                for _ in range(stepper.advance(elapsed_ms / _MILLISECONDS_PER_SECOND)):
                    self._scenes.update()
                self._scenes.draw(self._screen.surface)
                self._screen.present(window)
                pygame.display.flip()
                elapsed_ms = clock.tick(TICKS_PER_SECOND)
        finally:
            pygame.display.quit()

    def _open_window(self) -> pygame.Surface:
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
        "--scale", type=int, default=_DEFAULT_SCALE, help=f"initial window scale (max {MAX_SCALE})"
    )
    parser.add_argument("--seed", type=int, default=_DEFAULT_SEED, help="random seed")
    parser.add_argument("--theme", default=DEFAULT_THEME, help="packaged presentation theme")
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
    if args.scale < 1:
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

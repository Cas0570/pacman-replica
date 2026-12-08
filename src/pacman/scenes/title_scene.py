from __future__ import annotations

from collections.abc import Callable

import pygame

from pacman.config.constants import SCREEN_COLS
from pacman.domain.scoring import ScoreKeeper
from pacman.rendering.text import BitmapFont
from pacman.resources.theme import Theme
from pacman.scenes.scene import Scene

START_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
_TITLE = "PAC-MAN"
_PROMPT = "PRESS ENTER"
_HIGH_LABEL = "HIGH SCORE"
_TITLE_ROW = 11
_LABEL_ROW = 3
_VALUE_ROW = 4
_PROMPT_ROW = 20
PROMPT_BLINK_TICKS = 30  # (est.) half period of the PRESS ENTER blink


def _centered(text: str) -> int:
    return (SCREEN_COLS - len(text)) // 2


class TitleScene(Scene):
    """Show the game name, the session high score and a blinking PRESS ENTER."""

    def __init__(self, theme: Theme, scores: ScoreKeeper, on_start: Callable[[], None]) -> None:
        """Build the scene.

        Args:
            theme: The loaded theme (font and colours).
            scores: The session's score keeper; only its high score is shown.
            on_start: Called when Enter is pressed.
        """
        self._scores = scores
        self._on_start = on_start
        self._font = BitmapFont(theme.font, theme.manifest.font)
        self._text_color = theme.colors["text"]
        self._accent_color = theme.colors["text_accent"]
        self._tick = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        """Start a game on Enter."""
        if event.type == pygame.KEYDOWN and event.key in START_KEYS:
            self._on_start()

    def update(self) -> None:
        """Advance the prompt blink clock."""
        self._tick += 1

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the title, high score and prompt."""
        surface.fill((0, 0, 0))
        self._font.draw(surface, _TITLE, _centered(_TITLE), _TITLE_ROW, self._accent_color)
        self._font.draw(surface, _HIGH_LABEL, _centered(_HIGH_LABEL), _LABEL_ROW, self._text_color)
        if self._scores.high_score:  # nothing shown until points are scored
            value = str(self._scores.high_score)
            self._font.draw(surface, value, _centered(value), _VALUE_ROW, self._text_color)
        if self._tick // PROMPT_BLINK_TICKS % 2 == 0:
            self._font.draw(surface, _PROMPT, _centered(_PROMPT), _PROMPT_ROW, self._text_color)

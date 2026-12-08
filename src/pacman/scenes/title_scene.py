from __future__ import annotations

from collections.abc import Callable

import pygame

from pacman.config.constants import ONE_UP_BLINK_TICKS, SCREEN_COLS, SPRITE_SIZE, TILE_SIZE
from pacman.domain.scoring import ScoreKeeper
from pacman.rendering.animation import Animation
from pacman.rendering.sprite_sheet import SpriteSheet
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

# Ghost introduction (T710). Presentation-only (est.) timings in ticks; the manifest's
# ``attract.ghosts[].lines`` order decides which language is shown first. The sequence is:
# header, then for each ghost its sprite, its name and its nickname in the first language;
# after the last ghost the next language replaces the text ghost by ghost, then the prompt.
ATTRACT_HEADER_TICKS = 30  # header alone before the first sprite
ATTRACT_NAME_DELAY_TICKS = 30  # sprite appears, then the name
ATTRACT_NICKNAME_DELAY_TICKS = 30  # name appears, then the nickname
ATTRACT_GHOST_STEP_TICKS = 120  # from one ghost's sprite to the next
ATTRACT_LANGUAGE_PAUSE_TICKS = 60  # after the last nickname, before the next language
ATTRACT_REPLACE_STEP_TICKS = 90  # next-language text per ghost (name, then nickname)
ATTRACT_END_PAUSE_TICKS = 60  # after the last text, before PRESS ENTER appears
_ATTRACT_HEADER_ROW = 5
_ATTRACT_FIRST_ROW = 9
_ATTRACT_ROW_STEP = 3
_ATTRACT_SPRITE_COL = 3
_ATTRACT_NAME_COL = 6
_ATTRACT_NICKNAME_COL = 16
_ONE_UP_COL = 3
_HIGH_COL = 9
_TWO_UP_COL = 22
_HIGH_RIGHT_COL = 17  # one past the last digit, as in the HUD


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
        self._attract = theme.manifest.attract
        self._sprites: list[Animation] = []
        if self._attract is not None:
            sheet = SpriteSheet(theme.sprite_sheet, theme.manifest.sprite_sheet.frame_size)
            animations = theme.manifest.animations
            self._sprites = [
                Animation(sheet, animations[ghost.animation]) for ghost in self._attract.ghosts
            ]

    @property
    def prompt_tick(self) -> int:
        """Return the tick when PRESS ENTER appears (0 without an introduction)."""
        attract = self._attract
        if attract is None:
            return 0
        count = len(attract.ghosts)
        first_end = (
            ATTRACT_HEADER_TICKS
            + (count - 1) * ATTRACT_GHOST_STEP_TICKS
            + ATTRACT_NAME_DELAY_TICKS
            + ATTRACT_NICKNAME_DELAY_TICKS
        )
        languages = len(attract.ghosts[0].lines)
        replace_end = first_end + (languages - 1) * (
            ATTRACT_LANGUAGE_PAUSE_TICKS + count * ATTRACT_REPLACE_STEP_TICKS
        )
        return replace_end + ATTRACT_END_PAUSE_TICKS

    def _text_start(self, ghost: int, language: int) -> int:
        """Return the tick when ``ghost``'s name in ``language`` appears."""
        assert self._attract is not None
        count = len(self._attract.ghosts)
        if language == 0:
            return (
                ATTRACT_HEADER_TICKS + ghost * ATTRACT_GHOST_STEP_TICKS + ATTRACT_NAME_DELAY_TICKS
            )
        first_end = (
            ATTRACT_HEADER_TICKS
            + (count - 1) * ATTRACT_GHOST_STEP_TICKS
            + ATTRACT_NAME_DELAY_TICKS
            + ATTRACT_NICKNAME_DELAY_TICKS
        )
        block = ATTRACT_LANGUAGE_PAUSE_TICKS + count * ATTRACT_REPLACE_STEP_TICKS
        start = first_end + (language - 1) * block + ATTRACT_LANGUAGE_PAUSE_TICKS
        return start + ghost * ATTRACT_REPLACE_STEP_TICKS

    def handle_event(self, event: pygame.event.Event) -> None:
        """Start a game on Enter."""
        if event.type == pygame.KEYDOWN and event.key in START_KEYS:
            self._on_start()

    def update(self) -> None:
        """Advance the prompt blink clock."""
        self._tick += 1
        for sprite in self._sprites:
            sprite.tick()

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the title, high score and prompt."""
        surface.fill((0, 0, 0))
        if self._tick // ONE_UP_BLINK_TICKS % 2 == 0:
            self._font.draw(surface, "1UP", _ONE_UP_COL, _LABEL_ROW, self._text_color)
        self._font.draw(surface, "2UP", _TWO_UP_COL, _LABEL_ROW, self._text_color)
        if self._attract is None:
            self._font.draw(surface, _TITLE, _centered(_TITLE), _TITLE_ROW, self._accent_color)
        else:
            self._draw_attract(surface)
        self._font.draw(surface, _HIGH_LABEL, _HIGH_COL, _LABEL_ROW, self._text_color)
        if self._scores.high_score:  # nothing shown until points are scored
            value = str(self._scores.high_score)
            self._font.draw(
                surface, value, _HIGH_RIGHT_COL - len(value), _VALUE_ROW, self._text_color
            )
        shown = self._tick - self.prompt_tick
        if shown >= 0 and shown // PROMPT_BLINK_TICKS % 2 == 0:
            self._font.draw(surface, _PROMPT, _centered(_PROMPT), _PROMPT_ROW, self._text_color)

    def _draw_attract(self, surface: pygame.Surface) -> None:
        attract = self._attract
        assert attract is not None
        self._font.draw(
            surface,
            attract.header,
            _centered(attract.header),
            _ATTRACT_HEADER_ROW,
            self._text_color,
        )
        for index, ghost in enumerate(attract.ghosts):
            appears = ATTRACT_HEADER_TICKS + index * ATTRACT_GHOST_STEP_TICKS
            if self._tick < appears:
                continue
            row = _ATTRACT_FIRST_ROW + index * _ATTRACT_ROW_STEP
            x = _ATTRACT_SPRITE_COL * TILE_SIZE
            y = row * TILE_SIZE - (SPRITE_SIZE - TILE_SIZE) // 2
            surface.blit(self._sprites[index].current_frame, (x, y))
            language = max(
                (n for n in range(len(ghost.lines)) if self._tick >= self._text_start(index, n)),
                default=None,
            )
            if language is None:
                continue
            line = ghost.lines[language]
            self._font.draw(surface, line.name, _ATTRACT_NAME_COL, row, ghost.color)
            nickname_at = self._text_start(index, language) + ATTRACT_NICKNAME_DELAY_TICKS
            if self._tick >= nickname_at:
                self._font.draw(surface, line.nickname, _ATTRACT_NICKNAME_COL, row, ghost.color)

from __future__ import annotations

from collections.abc import Callable

import pygame

from pacman.config.constants import (
    DOT_POINTS,
    ENERGIZER_POINTS,
    SCREEN_COLS,
    SPRITE_SIZE,
    TILE_SIZE,
)
from pacman.core.geometry import TilePos
from pacman.domain.enums import PelletKind
from pacman.domain.pellets import PelletField
from pacman.domain.scoring import ScoreKeeper
from pacman.rendering.animation import Animation
from pacman.rendering.hud_view import (
    HIGH_LABEL_COL,
    HIGH_RIGHT_COL,
    LABEL_ROW,
    SCORE_LABEL_COL,
    SCORE_RIGHT_COL,
    TWO_UP_COL,
    VALUE_ROW,
)
from pacman.rendering.maze_view import PelletView
from pacman.rendering.sprite_sheet import SpriteSheet
from pacman.rendering.text import BitmapFont
from pacman.resources.theme import Theme
from pacman.scenes.scene import Scene

START_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
_TITLE = "PAC-MAN"
_PROMPT = "PRESS ENTER"
_HIGH_LABEL = "HIGH SCORE"
_TITLE_ROW = 11
_ZERO_SCORE = "00"  # the arcade shows 00 under 1UP from the start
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
ATTRACT_LEGEND_DELAY_TICKS = 30  # after the last text, the pellet legend appears
ATTRACT_END_PAUSE_TICKS = 60  # after the legend appears, before PRESS ENTER appears
_ATTRACT_HEADER_ROW = 6  # one tile higher than the third version (row 7)
_ATTRACT_FIRST_ROW = 8  # keeps the two-row distance to the header
_ATTRACT_ROW_STEP = 3
_ATTRACT_SPRITE_COL = 1  # the 16 px sprite covers columns 1 and 2 (before the shift)
_ATTRACT_PROMPT_ROW = 30  # below the legend (the plain title keeps row 20)
_LEGEND_DOT_ROW = 23
_LEGEND_ENERGIZER_ROW = 25
# The legend block (pellet, gap, two digits, gap, three-letter unit) is eight tiles wide,
# so columns 10..17 centre it on the 28 tile screen. Change these three to move it.
_LEGEND_PELLET_COL = 10
_LEGEND_POINTS_COL = 12
_LEGEND_UNIT_COL = 15
_LEGEND_UNIT = "PTS"
_LEGEND_SMALL_UNIT = "pts"  # the original font sheet's small glyphs, when the theme maps them
_ATTRACT_DASH = "-"
_ATTRACT_QUOTE = '"'
_ATTRACT_SPACE = " "
_ATTRACT_NAME_PREFIX = "-"  # directly before the names of the later (English) languages
_ATTRACT_NAME_ANCHOR = "H"  # every name starts under the header's first H (the dash under C)
_ATTRACT_WORD_BREAK = " "  # the header's last word (NICKNAME) starts the English nickname column
_ATTRACT_ANCHOR = "M"  # the header's last M: the closing quote lands in its column
_TWO_UP_COL = TWO_UP_COL  # the HUD's constant, so the two labels cannot drift apart
_ATTRACT_ALIGN = "A"  # the header's last A (the A of NICKNAME) sits under the P of 2UP
_ATTRACT_ALIGN_UNDER = "P"


def _centered(text: str) -> int:
    return (SCREEN_COLS - len(text)) // 2


def attract_header_col(header: str) -> int:
    """Return the column where the header starts.

    The A of NICKNAME (the header's last ``A``) lands in the column of the P of ``2UP``.
    """
    target = _TWO_UP_COL + "2UP".index(_ATTRACT_ALIGN_UNDER)
    return target - header.rindex(_ATTRACT_ALIGN)


def attract_shift(header: str) -> int:
    """Return how many columns the whole list moved right from its base layout."""
    return attract_header_col(header) - _centered(header)


def attract_name_col(header: str) -> int:
    """Return the column where every name starts: under the header's first ``H``."""
    return attract_header_col(header) + header.index(_ATTRACT_NAME_ANCHOR)


def attract_dash_count(name: str, nickname: str, header: str) -> int:
    """Return the dashes between ``name`` and the quoted ``nickname`` (at least one).

    The original-language line starts at the name column with no leading dash and its
    closing quote sits in the column of the header's last ``M`` (the M of NICKNAME), so
    every such line ends aligned. A line too long for that column keeps one dash.
    """
    anchor = attract_header_col(header) + header.rindex(_ATTRACT_ANCHOR)
    length = anchor - attract_name_col(header) + 1
    used = len(name) + len(nickname) + 2 * len(_ATTRACT_QUOTE)
    return max(1, length - used)


def attract_space_count(name: str, header: str) -> int:
    """Return the spaces between ``name`` and the opening quote of an English nickname.

    The first nickname letter (right after the quote) lands in the column of the
    header's N of NICKNAME. A name too long for that keeps one space.
    """
    letter = attract_header_col(header) + header.rfind(_ATTRACT_WORD_BREAK) + 1
    gap = letter - len(_ATTRACT_QUOTE) - (attract_name_col(header) + len(name))
    return max(1, gap)


def attract_tail(name: str, nickname: str, header: str, language: int) -> str:
    """Return what follows the name: dashes then ``"NICKNAME"`` (language 0), or spaces then it."""
    if language == 0:
        filler = _ATTRACT_DASH * attract_dash_count(name, nickname, header)
    else:
        filler = _ATTRACT_SPACE * attract_space_count(name, header)
    return filler + _ATTRACT_QUOTE + nickname + _ATTRACT_QUOTE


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
        self._unit = (
            _LEGEND_SMALL_UNIT
            if all(char in theme.manifest.font.charset for char in _LEGEND_SMALL_UNIT)
            else _LEGEND_UNIT
        )
        legend = PelletField(
            [
                (TilePos(_LEGEND_PELLET_COL, _LEGEND_DOT_ROW), PelletKind.DOT),
                (TilePos(_LEGEND_PELLET_COL, _LEGEND_ENERGIZER_ROW), PelletKind.ENERGIZER),
            ]
        )
        self._legend = PelletView(legend, theme)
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
        return replace_end + ATTRACT_LEGEND_DELAY_TICKS + ATTRACT_END_PAUSE_TICKS

    @property
    def legend_tick(self) -> int:
        """Return the tick when the pellet legend appears (0 without an introduction)."""
        if self._attract is None:
            return 0
        return self.prompt_tick - ATTRACT_END_PAUSE_TICKS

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
        """Start a game on Enter, once PRESS ENTER is visible (``prompt_tick``)."""
        if (
            event.type == pygame.KEYDOWN
            and event.key in START_KEYS
            and (self._tick >= self.prompt_tick)
        ):
            self._on_start()

    def update(self) -> None:
        """Advance the prompt blink clock."""
        self._tick += 1
        for sprite in self._sprites:
            sprite.tick()

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the title, high score and prompt."""
        surface.fill((0, 0, 0))
        self._font.draw(surface, "1UP", SCORE_LABEL_COL, LABEL_ROW, self._text_color)
        score = str(self._scores.score) if self._scores.score else _ZERO_SCORE
        self._font.draw(surface, score, SCORE_RIGHT_COL - len(score), VALUE_ROW, self._text_color)
        self._font.draw(surface, "2UP", _TWO_UP_COL, LABEL_ROW, self._text_color)
        if self._attract is None:
            self._font.draw(surface, _TITLE, _centered(_TITLE), _TITLE_ROW, self._accent_color)
        else:
            self._draw_attract(surface)
        self._font.draw(surface, _HIGH_LABEL, HIGH_LABEL_COL, LABEL_ROW, self._text_color)
        if self._scores.high_score:  # nothing shown until points are scored
            value = str(self._scores.high_score)
            self._font.draw(
                surface, value, HIGH_RIGHT_COL - len(value), VALUE_ROW, self._text_color
            )
        shown = self._tick - self.prompt_tick
        if shown >= 0 and shown // PROMPT_BLINK_TICKS % 2 == 0:
            row = _PROMPT_ROW if self._attract is None else _ATTRACT_PROMPT_ROW
            self._font.draw(surface, _PROMPT, _centered(_PROMPT), row, self._text_color)

    def _draw_attract(self, surface: pygame.Surface) -> None:
        attract = self._attract
        assert attract is not None
        self._font.draw(
            surface,
            attract.header,
            attract_header_col(attract.header),
            _ATTRACT_HEADER_ROW,
            self._text_color,
        )
        shift = attract_shift(attract.header)
        for index, ghost in enumerate(attract.ghosts):
            appears = ATTRACT_HEADER_TICKS + index * ATTRACT_GHOST_STEP_TICKS
            if self._tick < appears:
                continue
            row = _ATTRACT_FIRST_ROW + index * _ATTRACT_ROW_STEP
            x = (_ATTRACT_SPRITE_COL + shift) * TILE_SIZE
            y = row * TILE_SIZE - (SPRITE_SIZE - TILE_SIZE) // 2
            surface.blit(self._sprites[index].current_frame, (x, y))
            language = max(
                (n for n in range(len(ghost.lines)) if self._tick >= self._text_start(index, n)),
                default=None,
            )
            if language is None:
                continue
            line = ghost.lines[language]
            name_col = attract_name_col(attract.header)
            prefix = _ATTRACT_NAME_PREFIX if language > 0 else ""
            self._font.draw(surface, prefix + line.name, name_col - len(prefix), row, ghost.color)
            nickname_at = self._text_start(index, language) + ATTRACT_NICKNAME_DELAY_TICKS
            if self._tick >= nickname_at:
                tail = attract_tail(line.name, line.nickname, attract.header, language)
                self._font.draw(surface, tail, name_col + len(line.name), row, ghost.color)

        if self._tick >= self.legend_tick:
            self._draw_legend(surface)

    def _draw_legend(self, surface: pygame.Surface) -> None:
        self._legend.draw(surface, self._tick)
        for row, points in (
            (_LEGEND_DOT_ROW, DOT_POINTS),
            (_LEGEND_ENERGIZER_ROW, ENERGIZER_POINTS),
        ):
            self._font.draw(surface, str(points), _LEGEND_POINTS_COL, row, self._text_color)
            self._font.draw(surface, self._unit, _LEGEND_UNIT_COL, row, self._text_color)

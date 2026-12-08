"""Draw the bonus item and the points shown after it is eaten (MECHANICS 11.3, ASSETS 3.1)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pacman.config.constants import SPRITE_ANCHOR_X, SPRITE_ANCHOR_Y, TILE_SIZE
from pacman.domain.enums import BonusKind
from pacman.rendering.animation import Animation
from pacman.rendering.sprite_sheet import SpriteSheet

if TYPE_CHECKING:
    import pygame

    from pacman.domain.bonus import BonusItem
    from pacman.rendering.text import BitmapFont
    from pacman.resources.theme import Theme


class BonusView:
    """Draw the ``bonus.<kind>`` clip while the item is in the maze, then its points.

    The points text is centered on the item's position, on the tile row the
    item sits in (the bitmap font is tile-aligned).
    """

    def __init__(self, bonus: BonusItem, theme: Theme, font: BitmapFont) -> None:
        """Load one clip per item kind from the theme.

        Args:
            bonus: The world's bonus item.
            theme: The loaded theme with the ``bonus.<kind>`` clips.
            font: The bitmap font for the points text.
        """
        self._bonus = bonus
        self._font = font
        self._points_color = theme.colors["text_accent"]
        sheet = SpriteSheet(theme.sprite_sheet, theme.manifest.sprite_sheet.frame_size)
        animations = theme.manifest.animations
        self._clips = {
            kind: Animation(sheet, animations[f"bonus.{kind.name.lower()}"]) for kind in BonusKind
        }

    def update(self) -> None:
        """Advance the item's clip once per tick while it is in the maze."""
        if self._bonus.is_active:
            self._clips[self._bonus.kind].tick()

    def draw(self, surface: pygame.Surface) -> None:
        """Blit the item anchored on its center point (ASSETS 3.2), or the shown points."""
        position = self._bonus.position
        if self._bonus.is_active:
            frame = self._clips[self._bonus.kind].current_frame
            surface.blit(frame, (position.x - SPRITE_ANCHOR_X, position.y - SPRITE_ANCHOR_Y))
            return
        points = self._bonus.shown_points
        if points is None:
            return
        text = str(points)
        col = (position.x + 1) // TILE_SIZE - (len(text) + 1) // 2
        self._font.draw(surface, text, col, position.y // TILE_SIZE, self._points_color)

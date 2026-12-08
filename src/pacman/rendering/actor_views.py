from __future__ import annotations

import pygame

from pacman.config.constants import SPRITE_ANCHOR_X, SPRITE_ANCHOR_Y
from pacman.core.direction import Direction
from pacman.domain.actors.player import Player
from pacman.rendering.animation import Animation
from pacman.rendering.sprite_sheet import SpriteSheet
from pacman.resources.theme import Theme


class PlayerView:
    """Draw the player's movement clip for his facing direction."""

    def __init__(self, player: Player, theme: Theme) -> None:
        self._player = player
        sheet = SpriteSheet(theme.sprite_sheet, theme.manifest.sprite_sheet.frame_size)
        animations = theme.manifest.animations
        self._clips = {
            direction: Animation(sheet, animations[f"player.move.{direction.name.lower()}"])
            for direction in Direction
        }
        self._last_position = player.position

    def update(self) -> None:
        """Advance the clip once per tick, only while the player actually moves."""
        position = self._player.position
        if position != self._last_position:
            self._clips[self._player.direction].tick()
            self._last_position = position

    def draw(self, surface: pygame.Surface) -> None:
        """Blit the current frame anchored on the player's center point (ASSETS 3.2)."""
        frame = self._clips[self._player.direction].current_frame
        position = self._player.position
        surface.blit(frame, (position.x - SPRITE_ANCHOR_X, position.y - SPRITE_ANCHOR_Y))

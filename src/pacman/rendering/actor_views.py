from __future__ import annotations

import pygame

from pacman.config.constants import SPRITE_ANCHOR_X, SPRITE_ANCHOR_Y
from pacman.core.direction import Direction
from pacman.domain.actors.actor import Actor
from pacman.domain.actors.ghosts.ghost import Ghost
from pacman.domain.actors.player import Player
from pacman.domain.enums import GhostId
from pacman.rendering.animation import Animation
from pacman.rendering.sprite_sheet import SpriteSheet
from pacman.resources.theme import Theme


class _MovementClips:
    """Draw an actor's per-direction movement clip, advancing it only while it moves."""

    def __init__(self, actor: Actor, theme: Theme, key_prefix: str) -> None:
        self._actor = actor
        sheet = SpriteSheet(theme.sprite_sheet, theme.manifest.sprite_sheet.frame_size)
        animations = theme.manifest.animations
        self._clips = {
            direction: Animation(sheet, animations[f"{key_prefix}.{direction.name.lower()}"])
            for direction in Direction
        }
        self._last_position = actor.position

    def update(self) -> None:
        """Advance the clip once per tick, only while the actor actually moves."""
        position = self._actor.position
        if position != self._last_position:
            self._clips[self._actor.direction].tick()
            self._last_position = position

    def draw(self, surface: pygame.Surface) -> None:
        """Blit the current frame anchored on the actor's center point (ASSETS 3.2)."""
        frame = self._clips[self._actor.direction].current_frame
        position = self._actor.position
        surface.blit(frame, (position.x - SPRITE_ANCHOR_X, position.y - SPRITE_ANCHOR_Y))


class PlayerView:
    """Draw the player's movement clip for his facing direction."""

    def __init__(self, player: Player, theme: Theme) -> None:
        self._clips = _MovementClips(player, theme, "player.move")

    def update(self) -> None:
        """Advance the clip once per tick, only while the player actually moves."""
        self._clips.update()

    def draw(self, surface: pygame.Surface) -> None:
        """Blit the current frame anchored on the player's center point (ASSETS 3.2)."""
        self._clips.draw(surface)


class GhostView:
    """Draw a roaming ghost's ``ghost.<id>.move.<dir>`` clip (ASSETS 3.1)."""

    def __init__(self, ghost_id: GhostId, ghost: Ghost, theme: Theme) -> None:
        self._clips = _MovementClips(ghost, theme, f"ghost.{ghost_id.name.lower()}.move")

    def update(self) -> None:
        """Advance the clip once per tick, only while the ghost actually moves."""
        self._clips.update()

    def draw(self, surface: pygame.Surface) -> None:
        """Blit the current frame anchored on the ghost's center point (ASSETS 3.2)."""
        self._clips.draw(surface)

from __future__ import annotations

import pygame

from pacman.controls.keyboard import KeyboardController
from pacman.core.events import EventBus
from pacman.domain.maze import Maze
from pacman.domain.world import World
from pacman.rendering.actor_views import PlayerView
from pacman.rendering.maze_view import MazeView, PelletView
from pacman.rendering.text import BitmapFont
from pacman.resources.theme import Theme
from pacman.scenes.scene import Scene

_SCORE_ROW = 1
_SCORE_RIGHT_COL = 7  # the score's last digit sits in column 6
_ZERO_SCORE = "00"


class PlayScene(Scene):
    """Play the classic maze: steer the player, eat pellets and show the score."""

    def __init__(self, theme: Theme, bus: EventBus | None = None) -> None:
        self._world = World(Maze.classic())
        self._bus = bus if bus is not None else EventBus()
        self._controls = KeyboardController()
        self._maze_view = MazeView(self._world.maze, theme)
        self._pellet_view = PelletView(self._world.pellets, theme)
        self._player_view = PlayerView(self._world.player, theme)
        self._font = BitmapFont(theme.font, theme.manifest.font)
        self._text_color = theme.colors["text"]
        self._tick = 0

    @property
    def world(self) -> World:
        """Return the simulated world."""
        return self._world

    @property
    def bus(self) -> EventBus:
        """Return the bus that receives each tick's domain events."""
        return self._bus

    def handle_event(self, event: pygame.event.Event) -> None:
        """Pass keyboard events to the controller."""
        self._controls.handle_event(event)

    def update(self) -> None:
        """Run one world tick and publish its events."""
        for event in self._world.step(self._controls.intent()):
            self._bus.publish(event)
        self._player_view.update()
        self._tick += 1

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the maze, pellets, player and score."""
        self._maze_view.draw(surface)
        self._pellet_view.draw(surface, self._tick)
        self._player_view.draw(surface)
        score = str(self._world.score) if self._world.score else _ZERO_SCORE
        self._font.draw(surface, score, _SCORE_RIGHT_COL - len(score), _SCORE_ROW, self._text_color)

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

import pygame

from pacman.audio.sound_manager import DEFAULT_VOLUME, SoundManager
from pacman.audio.sound_player import PygameSoundPlayer, SoundPlayer
from pacman.config.constants import SCREEN_COLS
from pacman.controls.keyboard import KeyboardController
from pacman.core.events import EventBus
from pacman.domain.enums import GamePhaseKind
from pacman.domain.game_flow import GameFlow
from pacman.domain.maze import Maze
from pacman.domain.scoring import ScoreKeeper
from pacman.domain.world import World
from pacman.rendering.actor_views import GhostView, PlayerView
from pacman.rendering.bonus_view import BonusView
from pacman.rendering.debug_overlay import DebugOverlay
from pacman.rendering.hud_view import HudView
from pacman.rendering.maze_view import MazeView, PelletView
from pacman.rendering.text import BitmapFont
from pacman.resources.theme import Theme
from pacman.scenes.scene import Scene

_PAUSED_TEXT = "PAUSED"
_PAUSED_ROW = 20  # the READY! row (MECHANICS 2.2)


class PlayScene(Scene):
    """Play games on the classic maze through the game flow phases and show the score."""

    def __init__(
        self,
        theme: Theme,
        bus: EventBus | None = None,
        player: SoundPlayer | None = None,
        volume: float = DEFAULT_VOLUME,
        *,
        scores: ScoreKeeper | None = None,
        on_exit: Callable[[], None] | None = None,
        key_bindings: Mapping[str, Sequence[str]] | None = None,
    ) -> None:
        """Build the scene.

        Args:
            theme: The loaded theme.
            bus: The event bus; a new one when omitted.
            player: The sound player; a pygame one when omitted.
            volume: Master volume from 0.0 to 1.0.
            scores: The session's score keeper (keeps the high score); a new one when omitted.
            on_exit: Called when ESC is pressed or the game is over; without it a new game
                starts after GAME_OVER and ESC does nothing.
            key_bindings: Action name to key names; the defaults when omitted.
        """
        self._flow = GameFlow(Maze.classic(), scores=scores)
        self._on_exit = on_exit
        self._paused = False
        self._world = self._flow.world
        self._bus = bus if bus is not None else EventBus()
        sound_player = player if player is not None else PygameSoundPlayer(theme.sounds)
        self._sounds = SoundManager(sound_player, self._bus, self._flow, volume)
        self._controls = KeyboardController(key_bindings)
        self._maze_view = MazeView(self._world.maze, theme)
        self._pellet_view = PelletView(self._world.pellets, theme)
        self._player_view = PlayerView(self._world.player, theme)
        self._ghost_views = [
            (ghost_id, GhostView(ghost_id, ghost, theme, self._world.fright))
            for ghost_id, ghost in self._world.ghosts.items()
        ]
        self._debug_overlay = DebugOverlay(self._world, theme)
        self._font = BitmapFont(theme.font, theme.manifest.font)
        self._bonus_view = BonusView(self._world.bonus, theme, self._font)
        self._hud_view = HudView(self._flow, theme, self._font)
        self._accent_color = theme.colors["text_accent"]
        self._tick = 0

    @property
    def is_paused(self) -> bool:
        """Return whether P froze the game."""
        return self._paused

    @property
    def escape_quits(self) -> bool:
        """Return False: ESC returns to the title instead of closing the window."""
        return False

    @property
    def flow(self) -> GameFlow:
        """Return the game flow that runs the phases."""
        return self._flow

    @property
    def world(self) -> World:
        """Return the simulated world."""
        return self._world

    @property
    def debug_overlay(self) -> DebugOverlay:
        """Return the developer overlay that F1 toggles."""
        return self._debug_overlay

    @property
    def sounds(self) -> SoundManager:
        """Return the sound manager that M mutes."""
        return self._sounds

    @property
    def bus(self) -> EventBus:
        """Return the bus that receives each tick's domain events."""
        return self._bus

    def close(self) -> None:
        """Stop all sounds so they do not overlap the next scene's."""
        self._sounds.stop_all()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Pass keyboard events to the controller."""
        self._controls.handle_event(event)

    def update(self) -> None:
        """Run one game-flow tick, publish its events and toggle the debug overlay on F1.

        P pauses and resumes (not during READY!); while paused nothing advances. ESC and the end of
        GAME_OVER call ``on_exit`` (back to the title).
        """
        intent = self._controls.intent()
        if intent.debug_toggle:
            self._debug_overlay.toggle()
        if intent.mute_toggle:
            self._sounds.toggle_mute()
        if intent.quit and self._on_exit is not None:
            self._on_exit()
            return
        if intent.pause and (self._paused or self._flow.phase.kind is not GamePhaseKind.READY):
            self._paused = not self._paused
            if self._paused:
                self._sounds.silence_loop()
        if self._paused:
            return
        if intent.invincible_toggle:
            self._flow.world.invincible = not self._flow.world.invincible
        for event in self._flow.tick(intent):
            self._bus.publish(event)
        if self._flow.is_over:
            if self._on_exit is not None:
                self._on_exit()
                return
            self._flow.new_game()
        self._sounds.update()
        if self._flow.phase.moves_actors:
            self._bonus_view.update()
            self._player_view.update()
            for _, ghost_view in self._ghost_views:
                ghost_view.update()
        self._player_view.update_ready(self._flow.phase.kind == GamePhaseKind.READY)
        self._player_view.update_death(self._flow.phase.is_player_dying)
        self._maze_view.set_flashing(self._flow.phase.is_maze_flashing)
        self._maze_view.update()
        self._tick += 1

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the maze, pellets, bonus item, player, ghosts, HUD and the debug overlay."""
        self._maze_view.draw(surface)
        self._pellet_view.draw(surface, self._tick)
        self._bonus_view.draw(surface)
        phase = self._flow.phase
        if phase.player_visible:
            self._player_view.draw(surface)
        if phase.ghosts_visible:
            # MECHANICS 2.2: during GHOST_EATEN the eaten ghosts show their points instead.
            eaten = {event.ghost for event in phase.eaten_ghosts}
            for ghost_id, ghost_view in self._ghost_views:
                if ghost_id not in eaten:
                    ghost_view.draw(surface)
        self._hud_view.draw(surface, self._tick)
        if self._paused:
            col = (SCREEN_COLS - len(_PAUSED_TEXT)) // 2
            self._font.draw(surface, _PAUSED_TEXT, col, _PAUSED_ROW, self._accent_color)
        self._debug_overlay.draw(surface)

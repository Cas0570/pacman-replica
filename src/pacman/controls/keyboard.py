from __future__ import annotations

from types import MappingProxyType

import pygame

from pacman.core.direction import Direction
from pacman.core.intent import Intent

_DIRECTION_KEYS = MappingProxyType(
    {
        pygame.K_UP: Direction.UP,
        pygame.K_w: Direction.UP,
        pygame.K_LEFT: Direction.LEFT,
        pygame.K_a: Direction.LEFT,
        pygame.K_DOWN: Direction.DOWN,
        pygame.K_s: Direction.DOWN,
        pygame.K_RIGHT: Direction.RIGHT,
        pygame.K_d: Direction.RIGHT,
    }
)
PAUSE_KEY = pygame.K_p
QUIT_KEY = pygame.K_ESCAPE
DEBUG_KEY = pygame.K_F1
INVINCIBLE_KEY = pygame.K_F2
MUTE_KEY = pygame.K_m


class KeyboardController:
    """Turn pygame keyboard events into one ``Intent`` per simulation tick.

    A direction key held down keeps requesting its direction, like an arcade
    joystick; the most recently pressed held key wins. A key tapped and
    released between two ticks still reaches the next intent. Pause, quit and
    the debug, invincibility and mute toggles are reported once per key press.
    """

    def __init__(self) -> None:
        self.__held: list[int] = []
        self.__tapped: Direction | None = None
        self.__pause = False
        self.__quit = False
        self.__debug_toggle = False
        self.__invincible_toggle = False
        self.__mute_toggle = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """Record one keyboard event; other events are ignored."""
        if event.type == pygame.KEYDOWN:
            self.__key_down(event.key)
        elif event.type == pygame.KEYUP and event.key in self.__held:
            self.__held.remove(event.key)

    def intent(self) -> Intent:
        """Return the intent for the next tick and clear the one-shot presses."""
        direction = self.__tapped
        if self.__held:
            direction = _DIRECTION_KEYS[self.__held[-1]]
        intent = Intent(
            direction,
            self.__pause,
            self.__quit,
            self.__debug_toggle,
            self.__invincible_toggle,
            self.__mute_toggle,
        )
        self.__tapped = None
        self.__pause = self.__quit = self.__debug_toggle = False
        self.__invincible_toggle = self.__mute_toggle = False
        return intent

    def __key_down(self, key: int) -> None:
        direction = _DIRECTION_KEYS.get(key)
        if direction is not None:
            if key in self.__held:
                self.__held.remove(key)
            self.__held.append(key)
            self.__tapped = direction
        elif key == PAUSE_KEY:
            self.__pause = True
        elif key == QUIT_KEY:
            self.__quit = True
        elif key == DEBUG_KEY:
            self.__debug_toggle = True
        elif key == INVINCIBLE_KEY:
            self.__invincible_toggle = True
        elif key == MUTE_KEY:
            self.__mute_toggle = True

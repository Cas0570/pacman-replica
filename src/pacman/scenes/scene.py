from abc import ABC, abstractmethod

import pygame


class Scene(ABC):
    """Receive input, advance by one tick, and draw to the virtual screen."""

    @property
    def escape_quits(self) -> bool:
        """Return whether ESC closes the application (False when the scene handles ESC)."""
        return True

    def close(self) -> None:
        """Release what the scene started (sounds); called when another scene replaces it."""
        return None

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle one pygame event."""

    @abstractmethod
    def update(self) -> None:
        """Advance the scene by one simulation tick."""

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Draw the current scene state to the supplied surface."""

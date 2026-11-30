import pygame


class SpriteSheet:
    """Expose a surface as a grid of fixed-size frames."""

    def __init__(self, surface: pygame.Surface, frame_size: tuple[int, int]) -> None:
        self._surface = surface
        self._frame_size = frame_size
        self._frames: dict[tuple[int, int], pygame.Surface] = {}

    def frame(self, col: int, row: int) -> pygame.Surface:
        """Return the cached subsurface for a zero-based grid cell."""
        key = (col, row)
        if key not in self._frames:
            width, height = self._frame_size
            self._frames[key] = self._surface.subsurface((col * width, row * height, width, height))
        return self._frames[key]

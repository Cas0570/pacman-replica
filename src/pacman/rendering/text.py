import pygame
from pygame.typing import ColorLike

from pacman.config.constants import TILE_SIZE
from pacman.rendering.sprite_sheet import SpriteSheet
from pacman.resources.manifest import FontManifest


class BitmapFont:
    """Draw fixed-width glyphs from a theme font on the tile grid."""

    def __init__(self, surface: pygame.Surface, manifest: FontManifest) -> None:
        self._glyph_size = manifest.glyph_size
        columns = surface.get_width() // self._glyph_size[0]
        self._glyph_cells = {
            char: (index % columns, index // columns) for index, char in enumerate(manifest.charset)
        }
        self._mask = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        self._mask.blit(surface, (0, 0))
        self._mask.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_MAX)
        self._sheets: dict[tuple[int, int, int, int], SpriteSheet] = {}

    @staticmethod
    def width(text: str) -> int:
        """Return the text width in native pixels, including blank cells."""
        return len(text) * TILE_SIZE

    def draw(
        self, surface: pygame.Surface, text: str, col: int, row: int, color: ColorLike
    ) -> None:
        """Blit recoloured glyphs at a tile position, leaving unknown characters blank."""
        sheet = self._tinted_sheet(pygame.Color(color))
        for offset, char in enumerate(text):
            cell = self._glyph_cells.get(char)
            if cell is not None:
                surface.blit(sheet.frame(*cell), ((col + offset) * TILE_SIZE, row * TILE_SIZE))

    def _tinted_sheet(self, color: pygame.Color) -> SpriteSheet:
        key = (color.r, color.g, color.b, color.a)
        if key not in self._sheets:
            tinted = self._mask.copy()
            tinted.fill(color, special_flags=pygame.BLEND_RGBA_MULT)
            self._sheets[key] = SpriteSheet(tinted, self._glyph_size)
        return self._sheets[key]

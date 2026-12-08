"""Build the local, gitignored maze-art theme from a user-supplied screenshot (T707, D-050).

The output folder holds a copy of the placeholder theme plus ``maze.png``, a
transparent image that keeps only the wall pixels of the reference. Nothing
produced here may be committed or packaged: the output folder is gitignored.

Usage: ``uv run python -m tools.make_local_maze_theme REFERENCE.png [OUT_DIR]``
OUT_DIR defaults to ``src/pacman/assets/themes/original`` (gitignored).
"""

import shutil
import sys
from collections import deque
from importlib.resources import files
from pathlib import Path

import pygame

_WALL_RGB = (33, 33, 255)
_MIN_COMPONENT = 40  # drops ghost pupils and other small blue specks
_DEFAULT_OUT = Path(__file__).resolve().parents[1] / "src/pacman/assets/themes/original"


def extract_walls(reference: pygame.Surface) -> pygame.Surface:
    """Return a transparent surface keeping only large wall-coloured components."""
    width, height = reference.get_size()
    wall = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if reference.get_at((x, y))[:3] == _WALL_RGB
    }
    out = pygame.Surface((width, height), pygame.SRCALPHA)
    seen: set[tuple[int, int]] = set()
    for start in sorted(wall):
        if start in seen:
            continue
        component = [start]
        queue = deque([start])
        seen.add(start)
        while queue:
            x, y = queue.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nxt = (x + dx, y + dy)
                    if nxt in wall and nxt not in seen:
                        seen.add(nxt)
                        queue.append(nxt)
                        component.append(nxt)
        if len(component) >= _MIN_COMPONENT:
            for pixel in component:
                out.set_at(pixel, (*_WALL_RGB, 255))
    return out


def main(argv: list[str]) -> None:
    """Write the local theme folder."""
    if not argv:
        sys.exit(__doc__)
    reference = pygame.image.load(argv[0])
    target = Path(argv[1]) if len(argv) > 1 else _DEFAULT_OUT
    source = Path(str(files("pacman.assets.themes").joinpath("placeholder")))
    shutil.copytree(
        source, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__")
    )
    pygame.image.save(extract_walls(reference), str(target / "maze.png"))


if __name__ == "__main__":
    main(sys.argv[1:])

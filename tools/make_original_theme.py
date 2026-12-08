"""Build the local, gitignored ``original`` theme from a user-supplied source sheet (T707, T708).

The output folder holds a copy of the placeholder theme (sounds, font) plus three
files derived from the source sheet: ``maze.png`` (wall pixels only, placed on
the 224 x 288 screen), ``sprites.png`` (the sprite region, black made
transparent, on the source's own 16 px grid) and a ``manifest.json`` that maps
every animation key to source cells. Nothing produced here may be committed or
packaged: the output folder is gitignored (D-050, D-052), and this script holds
no image data.

Usage: ``uv run python -m tools.make_original_theme SOURCE.png [OUT_DIR]``
OUT_DIR defaults to ``src/pacman/assets/themes/original`` (gitignored).
"""

import json
import shutil
import sys
from collections import deque
from importlib.resources import files
from pathlib import Path

import pygame

from pacman.config.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE_SIZE
from pacman.core.geometry import TilePos

_WALL_RGB = (33, 33, 255)
_DOOR_RGB = (255, 183, 255)
_PELLET_RGB = (255, 183, 174)
_BLACK = (0, 0, 0)
_MIN_COMPONENT = 40  # drops stray small wall-coloured specks
_DEFAULT_OUT = Path(__file__).resolve().parents[1] / "src/pacman/assets/themes/original"

# Source layout (pixels): the left maze is 224 x 248 at the origin; the sprite
# region starts at x = 456 on a 16 px grid, 14 columns wide (cell = 16 x 16).
_MAZE_SIZE = (224, 248)
_MAZE_TOP = 3 * TILE_SIZE  # the screen has three rows above the maze
_SHEET_ORIGIN = (456, 0)
_SHEET_SIZE = (224, 208)
_CELL = 16

_DIRECTIONS = ("up", "left", "down", "right")
_GHOST_ROWS = {"chaser": 4, "ambusher": 5, "shy": 7, "flanker": 6}
# Source cell column of each direction's first ghost frame (frames come in pairs).
_GHOST_DIRECTION_COL = {"right": 0, "left": 2, "up": 4, "down": 6}
_EYES_COL = {"right": 8, "left": 9, "up": 10, "down": 11}
# Player rows in the source: the mouth-facing direction of each row.
_PLAYER_ROW = {"left": 1, "right": 0, "up": 2, "down": 3}
_DEATH_COLS = range(3, 14)
_BONUS_COLS = {
    "cherry": 3,
    "strawberry": 4,
    "peach": 5,  # the source's orange
    "apple": 6,
    "grapes": 7,  # the source's melon
    "starship": 8,
    "bell": 9,
    "key": 10,
}
_BONUS_ROW = 3
# Score popups: (x, y, width, height) of each value's text on the extracted sheet.
_POINTS_RECTS = {
    "200": (0, 132, 15, 7),
    "400": (16, 132, 15, 7),
    "800": (32, 132, 15, 7),
    "1600": (48, 132, 16, 7),
    "100": (2, 148, 13, 7),
    "300": (16, 148, 15, 7),
    "500": (32, 148, 15, 7),
    "700": (48, 148, 15, 7),
    "1000": (64, 148, 18, 7),
    "2000": (62, 164, 20, 7),
    "3000": (62, 180, 20, 7),
    "5000": (62, 196, 20, 7),
}
_ROUND_CELL = (2, 0)  # the full circle of the player rows
_GHOST_TICKS = 8
_FRIGHT_TICKS = 6
_PLAYER_TICKS = 3
_DEATH_TICKS = 4


def extract_walls(source: pygame.Surface) -> pygame.Surface:
    """Return a screen-sized transparent surface with only the maze's wall pixels."""
    width, height = _MAZE_SIZE
    wall = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if source.get_at((x, y))[:3] == _WALL_RGB
    }
    out = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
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
            for x, y in component:
                out.set_at((x, y + _MAZE_TOP), (*_WALL_RGB, 255))
    return out


def door_offset(source: pygame.Surface) -> int:
    """Return how many pixels below the default door bar the source draws its door."""
    width, height = _MAZE_SIZE
    top = min(
        y for y in range(height) for x in range(width) if source.get_at((x, y))[:3] == _DOOR_RGB
    )
    row = (top + _MAZE_TOP) // TILE_SIZE
    return top + _MAZE_TOP - (TilePos(0, row).center.y - 1)


def _pellet_components(source: pygame.Surface) -> list[list[tuple[int, int]]]:
    """Return the connected groups of pellet-coloured pixels in the source maze."""
    width, height = _MAZE_SIZE
    pixels = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if source.get_at((x, y))[:3] == _PELLET_RGB
    }
    groups: list[list[tuple[int, int]]] = []
    while pixels:
        start = pixels.pop()
        group = [start]
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for nxt in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if nxt in pixels:
                    pixels.remove(nxt)
                    group.append(nxt)
                    queue.append(nxt)
        groups.append(group)
    return groups


def cut_pellets(source: pygame.Surface, sheet: pygame.Surface) -> dict[str, object]:
    """Copy the source's dot and energizer pixels to a new bottom row of ``sheet``.

    Returns the manifest ``pellet_sprites`` entries (D-054). ``sheet`` must have
    been created with room for it (see ``extract_sheet``); the energizer is
    cut as its whole 8 x 8 tile, each at the place it has inside its tile, so the
    sheet cell shows the picture where the game draws it (offset [0, 0]).
    """
    groups = _pellet_components(source)
    top = _SHEET_SIZE[1]
    entries: dict[str, object] = {}
    for key, group, left in (
        ("dot", min(groups, key=len), 0),
        ("energizer", max(groups, key=len), _CELL),
    ):
        xs = [x for x, _ in group]
        ys = [y for _, y in group]
        box = pygame.Rect(
            min(xs) // TILE_SIZE * TILE_SIZE,
            min(ys) // TILE_SIZE * TILE_SIZE,
            TILE_SIZE,
            TILE_SIZE,
        )
        for x, y in group:
            sheet.set_at((left + x - box.x, top + y - box.y), source.get_at((x, y)))
        entries[key] = {"rect": [left, top, TILE_SIZE, TILE_SIZE], "offset": [0, 0]}
    return entries


def extract_sheet(source: pygame.Surface) -> pygame.Surface:
    """Return the sprite region on its own grid with black made transparent.

    The sheet gets one extra 16 px row at the bottom for the pellet pictures.
    """
    region = pygame.Rect(_SHEET_ORIGIN, _SHEET_SIZE)
    out = pygame.Surface((_SHEET_SIZE[0], _SHEET_SIZE[1] + _CELL), pygame.SRCALPHA)
    for y in range(region.height):
        for x in range(region.width):
            color = source.get_at((region.x + x, region.y + y))
            if color[:3] != _BLACK:
                out.set_at((x, y), color)
    return out


def used_rects(manifest: dict[str, object]) -> list[pygame.Rect]:
    """Return every sheet rect the manifest references (frames, popups, pellets).

    Frame cells use the manifest's ``frame_size``; ``points`` and
    ``pellet_sprites`` carry their own rects.
    """
    width, height = manifest["sprite_sheet"]["frame_size"]  # type: ignore[index]
    rects = [
        pygame.Rect(col * width, row * height, width, height)
        for clip in manifest["animations"].values()  # type: ignore[attr-defined]
        for col, row in clip["frames"]
    ]
    rects += [pygame.Rect(rect) for rect in manifest.get("points", {}).values()]  # type: ignore[attr-defined]
    rects += [
        pygame.Rect(entry["rect"])
        for entry in manifest.get("pellet_sprites", {}).values()  # type: ignore[attr-defined]
    ]
    return rects


def blank_unused(sheet: pygame.Surface, rects: list[pygame.Rect]) -> None:
    """Make every pixel of ``sheet`` outside ``rects`` fully transparent (D-055)."""
    keep = pygame.Surface(sheet.get_size(), pygame.SRCALPHA)
    for rect in rects:
        keep.blit(sheet, rect.topleft, rect)
    sheet.fill((0, 0, 0, 0))
    sheet.blit(keep, (0, 0))


def _clip(frames: list[tuple[int, int]], ticks: int, loop: bool = True) -> dict[str, object]:
    return {"frames": [list(frame) for frame in frames], "ticks_per_frame": ticks, "loop": loop}


def build_animations() -> dict[str, object]:
    """Map every manifest animation key to cells of the source sprite grid."""
    clips: dict[str, object] = {}
    for direction in _DIRECTIONS:
        row = _PLAYER_ROW[direction]
        # wide, narrow, round, narrow: the chomp cycle; frame 0 is the life icon.
        clips[f"player.move.{direction}"] = _clip(
            [(0, row), (1, row), (2, row), (1, row)], _PLAYER_TICKS
        )
        clips[f"ghost.eyes.{direction}"] = _clip([(_EYES_COL[direction], 5)], 1)
        for ghost, row_ in _GHOST_ROWS.items():
            col = _GHOST_DIRECTION_COL[direction]
            clips[f"ghost.{ghost}.move.{direction}"] = _clip(
                [(col, row_), (col + 1, row_)], _GHOST_TICKS
            )
    clips["player.round"] = _clip([_ROUND_CELL], 1)
    clips["player.death"] = _clip([(col, 0) for col in _DEATH_COLS], _DEATH_TICKS, loop=False)
    clips["ghost.frightened"] = _clip([(8, 4), (9, 4)], _FRIGHT_TICKS)
    clips["ghost.flashing"] = _clip([(10, 4), (11, 4)], _FRIGHT_TICKS)
    for bonus, col in _BONUS_COLS.items():
        clips[f"bonus.{bonus}"] = _clip([(col, _BONUS_ROW)], 1)
    return clips


def _hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def build_manifest(
    base: dict[str, object], offset: int, pellets: dict[str, object]
) -> dict[str, object]:
    """Return the placeholder manifest retargeted at the source sheet and its pellet pictures."""
    manifest = dict(base)
    manifest["name"] = "Original"
    manifest["animations"] = build_animations()
    manifest["door_offset_y"] = offset
    manifest.pop("pellets", None)
    manifest["pellet_sprites"] = pellets
    manifest["points"] = {value: list(rect) for value, rect in _POINTS_RECTS.items()}
    colors = dict(base["colors"])  # type: ignore[call-overload]
    colors.update(
        background="#000000",
        wall=_hex(_WALL_RGB),
        door=_hex(_DOOR_RGB),
        pellet=_hex(_PELLET_RGB),
        wall_flash="#FFFFFF",
    )
    manifest["colors"] = colors
    return manifest


def main(argv: list[str]) -> None:
    """Write the local theme folder."""
    if not argv:
        sys.exit(__doc__)
    source = pygame.image.load(argv[0])
    target = Path(argv[1]) if len(argv) > 1 else _DEFAULT_OUT
    base_folder = Path(str(files("pacman.assets.themes").joinpath("placeholder")))
    shutil.copytree(
        base_folder, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__")
    )
    pygame.image.save(extract_walls(source), str(target / "maze.png"))
    sheet = extract_sheet(source)
    pellets = cut_pellets(source, sheet)
    base = json.loads((base_folder / "manifest.json").read_text(encoding="utf-8"))
    manifest = build_manifest(base, door_offset(source), pellets)
    blank_unused(sheet, used_rects(manifest))
    pygame.image.save(sheet, str(target / "sprites.png"))
    (target / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])

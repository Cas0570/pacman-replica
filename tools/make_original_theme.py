"""Build the local, gitignored ``original`` theme from a user-supplied source sheet (T707, T708).

The output folder holds a copy of the placeholder theme (sounds, font) plus three
files derived from the source sheet: ``maze.png`` (wall pixels only, placed on
the 224 x 288 screen), ``sprites.png`` (the sprite region, black made
transparent, on the source's own 16 px grid) and a ``manifest.json`` that maps
every animation key to source cells. Nothing produced here may be committed or
packaged: the output folder is gitignored (D-050, D-052), and this script holds
no image data.

T709: the source is one zip (or a folder) holding ``sprites.png`` (sprites and
maze) and ``font.png`` (the colour-row font). The font is cut on its 8 x 8 grid
into ``font.png`` with a ``font.blocks`` manifest entry (D-056); the logo word
and every glyph the game never draws are blanked. The theme is built in a
temporary folder next to the target and replaces it only when the build
succeeds.

Usage: ``uv run python -m tools.make_original_theme SOURCE.zip [OUT_DIR]``
OUT_DIR defaults to ``src/pacman/assets/themes/original`` (gitignored).
"""

import io
import json
import shutil
import sys
import tempfile
import zipfile
from collections import Counter, deque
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

# Font sheet (T709): 16 glyph columns, blocks of four glyph rows (three of
# glyphs, one holding a logo word that is never copied), one block per colour.
# Charset cells in row-major order; control characters mark cells the game never
# draws, ' ', '.' and ':' sit in blank cells. The cells after the copyright sign hold the small
# "pts" glyphs of the start screen legend, named by the lowercase letters p, t and s.
_FONT_CHARSET = 'ABCDEFGHIJKLMNO PQRSTUVWXYZ!\x01pts0123456789/-".:\x06'
_FONT_COLUMNS = 16
_FONT_BLOCK_ROWS = 4
_ACCENT_BLOCK = 6  # the last block: READY!, PAUSED and popups
_RED_BLOCK = 1  # the #FF0000 block: GAME OVER (T505)
_FONT_SIZE = (128, 224)
_FONT_KEPT = frozenset('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!/-"pts')
_SPRITES_MIN_SIZE = (_SHEET_ORIGIN[0] + _SHEET_SIZE[0], _SHEET_SIZE[1])
_MAX_MEMBER_BYTES = 16 * 1024 * 1024
_SPRITES_NAME = "sprites.png"
_FONT_NAME = "font.png"


class BuildError(Exception):
    """A source file is missing or unusable; the existing theme stays untouched."""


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


# Title introduction (T710, D-057): the arcade's names, nicknames and font colour blocks
# (strings only; characters limited to the font's A-Z, 0-9, ! / -). Each ghost lists its
# lines in display order, original language first, then English.
_ATTRACT_HEADER = "CHARACTER / NICKNAME"
_ATTRACT = (
    ("chaser", 1, (("OIKAKE", "AKABEI"), ("SHADOW", "BLINKY"))),
    ("ambusher", 2, (("MACHIBUSE", "PINKY"), ("SPEEDY", "PINKY"))),
    ("flanker", 3, (("KIMAGURE", "AOSUKE"), ("BASHFUL", "INKY"))),
    ("shy", 4, (("OTOBOKE", "GUZUTA"), ("POKEY", "CLYDE"))),
)


def build_attract(font: dict[str, object]) -> dict[str, object]:
    """Return the manifest ``attract`` section with colours from the font blocks."""
    return {
        "header": _ATTRACT_HEADER,
        "ghosts": [
            {
                "animation": f"ghost.{ghost}.move.right",
                "color": _first_block(font, block),
                "lines": [list(line) for line in lines],
            }
            for ghost, block, lines in _ATTRACT
        ],
    }


def _first_block(font: dict[str, object], index: int) -> str:
    """Return the colour of the ``index``-th font block."""
    blocks: dict[str, int] = font["blocks"]  # type: ignore[assignment]
    return list(blocks)[index]


def _hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def build_manifest(
    base: dict[str, object],
    offset: int,
    pellets: dict[str, object],
    font: dict[str, object],
) -> dict[str, object]:
    """Return the placeholder manifest retargeted at the source sheet and its pellet pictures."""
    manifest = dict(base)
    manifest["name"] = "Original"
    manifest["animations"] = build_animations()
    manifest["door_offset_y"] = offset
    manifest.pop("pellets", None)
    manifest["pellet_sprites"] = pellets
    manifest["font"] = font
    manifest["attract"] = build_attract(font)
    manifest["points"] = {value: list(rect) for value, rect in _POINTS_RECTS.items()}
    colors = dict(base["colors"])  # type: ignore[call-overload]
    colors.update(
        background="#000000",
        wall=_hex(_WALL_RGB),
        door=_hex(_DOOR_RGB),
        pellet=_hex(_PELLET_RGB),
        wall_flash="#FFFFFF",
        text=_first_block(font, 0),
        text_accent=_first_block(font, _ACCENT_BLOCK),
        text_red=_first_block(font, _RED_BLOCK),
    )
    manifest["colors"] = colors
    return manifest


def _load_image(data: bytes, name: str, minimum: tuple[int, int]) -> pygame.Surface:
    try:
        image = pygame.image.load(io.BytesIO(data), name)
    except pygame.error as exc:
        raise BuildError(f"{name} is not a readable image: {exc}") from exc
    if image.get_width() < minimum[0] or image.get_height() < minimum[1]:
        raise BuildError(f"{name} is {image.get_size()}, expected at least {minimum}")
    return image


def load_sources(source: Path) -> tuple[pygame.Surface, pygame.Surface]:
    """Return ``(sprites, font)`` images from a zip or a folder holding both files."""
    members: dict[str, bytes] = {}
    if source.is_dir():
        for name in (_SPRITES_NAME, _FONT_NAME):
            path = source / name
            if path.is_file():
                members[name] = path.read_bytes()
    elif source.is_file():
        try:
            with zipfile.ZipFile(source) as archive:
                for info in archive.infolist():
                    base = info.filename.rsplit("/", 1)[-1]
                    if info.is_dir() or base not in (_SPRITES_NAME, _FONT_NAME):
                        continue
                    if base in members:
                        raise BuildError(f"{source.name} holds more than one {base}")
                    if info.file_size > _MAX_MEMBER_BYTES:
                        raise BuildError(f"{info.filename} is too large")
                    members[base] = archive.read(info)
        except zipfile.BadZipFile as exc:
            raise BuildError(f"{source} is not a valid zip file: {exc}") from exc
    else:
        raise BuildError(f"{source} does not exist")
    for name in (_SPRITES_NAME, _FONT_NAME):
        if name not in members:
            raise BuildError(f"{source} has no {name}")
    return (
        _load_image(members[_SPRITES_NAME], _SPRITES_NAME, _SPRITES_MIN_SIZE),
        _load_image(members[_FONT_NAME], _FONT_NAME, _FONT_SIZE),
    )


def cut_font(source: pygame.Surface) -> tuple[pygame.Surface, dict[str, object]]:
    """Return the cleaned font sheet and the manifest ``font`` entry (D-056).

    Black becomes transparent; only cells of characters the game draws are kept
    (so the logo word and unused glyphs are blank). Each block's colour is its
    most common opaque pixel colour.
    """
    cell = TILE_SIZE
    out = pygame.Surface(_FONT_SIZE, pygame.SRCALPHA)
    blocks: dict[str, int] = {}
    for block in range(_FONT_SIZE[1] // cell // _FONT_BLOCK_ROWS):
        top = block * _FONT_BLOCK_ROWS
        colors: Counter[tuple[int, int, int]] = Counter()
        for index, char in enumerate(_FONT_CHARSET):
            if char not in _FONT_KEPT:
                continue
            col, row = index % _FONT_COLUMNS, top + index // _FONT_COLUMNS
            for y in range(cell):
                for x in range(cell):
                    pixel = source.get_at((col * cell + x, row * cell + y))
                    if pixel[:3] != _BLACK:
                        out.set_at((col * cell + x, row * cell + y), pixel)
                        colors[(pixel.r, pixel.g, pixel.b)] += 1
        if not colors:
            raise BuildError(f"font block {block} holds no glyph pixels")
        key = _hex(colors.most_common(1)[0][0])
        if key in blocks:
            raise BuildError(f"font blocks share the colour {key}")
        blocks[key] = top
    entry: dict[str, object] = {
        "file": "font.png",
        "glyph_size": [cell, cell],
        "charset": _FONT_CHARSET,
        "blocks": blocks,
    }
    return out, entry


def build_theme(sprites: pygame.Surface, font: pygame.Surface, target: Path) -> None:
    """Build the theme into a temporary folder, then replace ``target`` with it."""
    base_folder = Path(str(files("pacman.assets.themes").joinpath("placeholder")))
    target.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=".original-build-", dir=target.parent))
    backup = work / "previous"
    try:
        staged = work / "theme"
        shutil.copytree(base_folder, staged, ignore=shutil.ignore_patterns("__pycache__"))
        pygame.image.save(extract_walls(sprites), str(staged / "maze.png"))
        sheet = extract_sheet(sprites)
        pellets = cut_pellets(sprites, sheet)
        font_sheet, font_entry = cut_font(font)
        base = json.loads((base_folder / "manifest.json").read_text(encoding="utf-8"))
        manifest = build_manifest(base, door_offset(sprites), pellets, font_entry)
        blank_unused(sheet, used_rects(manifest))
        pygame.image.save(sheet, str(staged / "sprites.png"))
        pygame.image.save(font_sheet, str(staged / "font.png"))
        (staged / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", "utf-8")
        if target.exists():
            target.rename(backup)
        try:
            staged.rename(target)
        except OSError:
            if backup.exists():
                backup.rename(target)
            raise
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv: list[str]) -> None:
    """Build the local theme folder from a zip (or folder) of source images."""
    if not argv:
        sys.exit(__doc__)
    target = Path(argv[1]) if len(argv) > 1 else _DEFAULT_OUT
    try:
        sprites, font = load_sources(Path(argv[0]))
        build_theme(sprites, font, target)
    except (BuildError, IndexError, ValueError) as exc:
        sys.exit(f"make_original_theme: {exc}; the existing theme was left untouched")


if __name__ == "__main__":
    main(sys.argv[1:])

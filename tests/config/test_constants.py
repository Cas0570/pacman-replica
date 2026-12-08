"""Consistency checks for config/constants.py (MECHANICS 0, 1.2, 1.3, 11, 14)."""

import re
from pathlib import Path

from pacman.config import constants as c
from pacman.core.geometry import TilePos


def test_screen_size() -> None:
    assert (c.SCREEN_WIDTH, c.SCREEN_HEIGHT) == (224, 288)
    assert c.MAZE_ROW_OFFSET + c.MAZE_ROWS + 2 == c.SCREEN_ROWS


def test_base_speed_per_tick() -> None:
    assert abs(c.BASE_SPEED_PX_PER_TICK - 1.2626262708) < 1e-9


# MECHANICS 1.2: positions sit on the tiles the spec names.
def test_key_locations_are_on_their_tiles() -> None:
    assert c.PLAYER_START.tile == TilePos(13, 26)
    assert c.HOUSE_EXIT.tile == TilePos(13, 14)
    assert c.HOUSE_SLOT_CENTER.tile == TilePos(13, 17)
    assert c.HOUSE_SLOT_LEFT.tile == TilePos(11, 17)
    assert c.HOUSE_SLOT_RIGHT.tile == TilePos(15, 17)
    assert c.BONUS_POSITION.tile == c.BONUS_TILE
    assert c.BONUS_TILE.row == c.MESSAGE_ROW


# MECHANICS 1.2: "between tiles 13 and 14" = halfway between the two tile centers.
def test_centered_positions_sit_between_tiles_13_and_14() -> None:
    halfway = (TilePos(13, 0).center.x + TilePos(14, 0).center.x) // 2
    for pos in (c.PLAYER_START, c.HOUSE_EXIT, c.HOUSE_SLOT_CENTER, c.BONUS_POSITION):
        assert pos.x == halfway
    assert c.HOUSE_EXIT.y == c.EYES_TARGET_TILE.center.y
    assert halfway == c.HOUSE_ENTRY_X


def test_house_slots_are_two_tiles_apart() -> None:
    step = 2 * c.TILE_SIZE
    assert c.HOUSE_SLOT_CENTER.x - c.HOUSE_SLOT_LEFT.x == step
    assert c.HOUSE_SLOT_RIGHT.x - c.HOUSE_SLOT_CENTER.x == step


# MECHANICS 1.3
def test_tunnel_wrap_covers_hidden_tiles() -> None:
    hidden_px = c.TUNNEL_HIDDEN_TILES * c.TILE_SIZE
    assert -hidden_px == c.TUNNEL_WRAP_MIN_X
    assert c.SCREEN_WIDTH + hidden_px == c.TUNNEL_WRAP_MAX_X
    assert len(c.NO_UP_TILES) == 4


# MECHANICS 6.1: scatter targets are the four screen corners' neighbourhoods.
def test_scatter_targets() -> None:
    assert TilePos(25, 0) == c.CHASER_SCATTER_TARGET
    assert TilePos(2, 0) == c.AMBUSHER_SCATTER_TARGET
    assert TilePos(27, 35) == c.FLANKER_SCATTER_TARGET
    assert TilePos(0, 35) == c.SHY_SCATTER_TARGET


# MECHANICS 11
def test_scoring_values() -> None:
    assert c.DOT_COUNT + c.ENERGIZER_COUNT == 244
    assert c.GHOST_POINTS == (200, 400, 800, 1600)
    assert c.BONUS_SPAWN_PELLETS == (70, 170)
    assert c.EXTRA_LIFE_SCORE == 10_000


_MECHANICS = Path(__file__).resolve().parents[2] / "docs" / "spec" / "MECHANICS.md"


def _section_14_rows() -> list[tuple[list[str], list[str]]]:
    """Return (constant names, values) for each row of the MECHANICS 14 table."""
    text = _MECHANICS.read_text(encoding="utf-8")
    section = text.split("## 14 ", 1)[1]
    rows = []
    for line in section.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if not line.startswith("| `") or len(cells) < 2:
            continue
        names = re.findall(r"`(\w+)`", cells[0])
        values = [value.strip() for value in cells[1].split("/")]
        rows.append((names, values))
    return rows


# MECHANICS 14: every (est.) constant exists with the documented value.
def test_section_14_matches_the_constants() -> None:
    rows = _section_14_rows()
    checked = 0
    for names, values in rows:
        for name, value in zip(names, values, strict=True):
            actual = getattr(c, name)
            number = re.match(r"\d+", value)
            if number is None:  # "any fixed int"
                assert isinstance(actual, int)
            else:
                assert actual == int(number.group()), name
            checked += 1
    assert checked == 16

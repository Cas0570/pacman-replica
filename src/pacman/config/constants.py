"""Game-wide constants: screen geometry, tick rate, key locations and tuning values.

Every value cites the MECHANICS section it comes from. Values marked (est.)
are not in the source and may be tuned after play-testing (MECHANICS 14).
Per-level values live in ``pacman.domain.levels``.
"""

from typing import Final

from pacman.core.geometry import PixelPos, TilePos

# --------------------------------------------------------------------------
# Screen and tiles (MECHANICS 0)
# --------------------------------------------------------------------------
TILE_SIZE: Final = 8
SCREEN_COLS: Final = 28
SCREEN_ROWS: Final = 36
SCREEN_WIDTH: Final = SCREEN_COLS * TILE_SIZE  # 224 px
SCREEN_HEIGHT: Final = SCREEN_ROWS * TILE_SIZE  # 288 px
MAZE_ROWS: Final = 31  # rows in data/maze_classic.txt
MAZE_ROW_OFFSET: Final = 3  # maze file row 0 = screen row 3
TILE_CENTER_OFFSET_X: Final = 3  # center point of a tile, D-006
TILE_CENTER_OFFSET_Y: Final = 4

# Sprites (ASSETS 3.2): 16 x 16, top-left drawn at (x - 7, y - 8).
SPRITE_SIZE: Final = 16
SPRITE_ANCHOR_X: Final = 7
SPRITE_ANCHOR_Y: Final = 8

# --------------------------------------------------------------------------
# Time and speed (MECHANICS 0, D-005)
# --------------------------------------------------------------------------
TICK_RATE: Final = 60  # simulation ticks per second
BASE_SPEED_PX_PER_S: Final = 75.75757625  # 100 % speed
BASE_SPEED_PX_PER_TICK: Final = BASE_SPEED_PX_PER_S / TICK_RATE  # ~1.2626 px

# --------------------------------------------------------------------------
# Key locations (MECHANICS 1.2), screen coordinates
# --------------------------------------------------------------------------
PLAYER_START: Final = PixelPos(111, 212)  # facing LEFT
HOUSE_EXIT: Final = PixelPos(111, 116)  # also the chaser's start, facing LEFT
HOUSE_SLOT_CENTER: Final = PixelPos(111, 140)  # ambusher start, facing DOWN
HOUSE_SLOT_LEFT: Final = PixelPos(95, 140)  # flanker start, facing UP
HOUSE_SLOT_RIGHT: Final = PixelPos(127, 140)  # shy start, facing UP
DOOR_TILES: Final = (TilePos(13, 15), TilePos(14, 15))
BONUS_POSITION: Final = PixelPos(111, 164)
BONUS_TILE: Final = TilePos(13, 20)  # MECHANICS 11.3
MESSAGE_ROW: Final = 20  # READY! / GAME OVER text row

# --------------------------------------------------------------------------
# Special zones (MECHANICS 1.3)
# --------------------------------------------------------------------------
TUNNEL_ROW: Final = 17
TUNNEL_HIDDEN_TILES: Final = 2  # hidden tunnel tiles beyond each screen edge
TUNNEL_WRAP_MIN_X: Final = -16  # x wraps within [TUNNEL_WRAP_MIN_X, TUNNEL_WRAP_MAX_X)
TUNNEL_WRAP_MAX_X: Final = 240
NO_UP_TILES: Final = frozenset({TilePos(12, 14), TilePos(15, 14), TilePos(12, 26), TilePos(15, 26)})

# --------------------------------------------------------------------------
# Ghost targeting (MECHANICS 6, 9.1)
# --------------------------------------------------------------------------
CHASER_SCATTER_TARGET: Final = TilePos(25, 0)
AMBUSHER_SCATTER_TARGET: Final = TilePos(2, 0)
FLANKER_SCATTER_TARGET: Final = TilePos(27, 35)
SHY_SCATTER_TARGET: Final = TilePos(0, 35)
AMBUSHER_LOOKAHEAD_TILES: Final = 4  # MECHANICS 6.3
FLANKER_PIVOT_TILES: Final = 2  # MECHANICS 6.4
SHY_CHASE_MIN_DISTANCE_SQ: Final = 64  # MECHANICS 6.5: chase when >= 8 tiles away
EYES_TARGET_TILE: Final = TilePos(13, 14)  # MECHANICS 9.1
HOUSE_ENTRY_X: Final = 111  # eyes turn down into the house here (9.1)
FRIGHT_FLASH_TICKS_PER_FLASH: Final = 14  # (est.) MECHANICS 8.3

# --------------------------------------------------------------------------
# Pellets, scoring, lives, bonus (MECHANICS 4.5, 8.4, 11)
# --------------------------------------------------------------------------
DOT_COUNT: Final = 240
ENERGIZER_COUNT: Final = 4
DOT_PAUSE_TICKS: Final = 1  # MECHANICS 4.5
ENERGIZER_PAUSE_TICKS: Final = 3
DOT_POINTS: Final = 10  # MECHANICS 11.1
ENERGIZER_POINTS: Final = 50
GHOST_POINTS: Final = (200, 400, 800, 1600)  # 1st..4th ghost per energizer, 8.4
STARTING_LIVES: Final = 3  # MECHANICS 11.2
EXTRA_LIFE_SCORE: Final = 10_000
BONUS_SPAWN_PELLETS: Final = (70, 170)  # MECHANICS 11.3
BONUS_MIN_LIFETIME_TICKS: Final = 540  # 9 s
BONUS_LIFETIME_RANDOM_TICKS: Final = 60  # + rng.randrange(60) -> 9-10 s
HUD_BONUS_HISTORY: Final = 7  # level items shown in the HUD

# --------------------------------------------------------------------------
# Values not in the source (est.), MECHANICS 14
# --------------------------------------------------------------------------
READY_NEW_GAME_TICKS: Final = 240
READY_TICKS: Final = 120
GHOST_EATEN_FREEZE_TICKS: Final = 60
DEATH_FREEZE_TICKS: Final = 60
DEATH_ANIMATION_TICKS: Final = 90
LEVEL_CLEAR_FREEZE_TICKS: Final = 60
MAZE_FLASH_TICKS: Final = 96
GAME_OVER_TICKS: Final = 180
EYES_SPEED_PCT: Final = 160
HOUSE_SPEED_PCT: Final = 50
HOUSE_BOUNCE_PX: Final = 4
BONUS_POINTS_DISPLAY_TICKS: Final = 120
ENERGIZER_BLINK_TICKS: Final = 10
ONE_UP_BLINK_TICKS: Final = 16  # (est.) MECHANICS 14
RNG_SEED: Final = 1980

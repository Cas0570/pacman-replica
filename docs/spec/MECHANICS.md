# MECHANICS — gameplay source of truth

This file defines how the game behaves. Code must match it; tests cite its
section numbers (`# MECHANICS 6.3`). If code and this file disagree, this file
wins until a decision in `docs/memory/DECISIONS.md` changes it.

- **Primary source:** *The Pac-Man Dossier* by Jamey Pittman
  (pacman.holenet.info), Appendix A and chapters 2–4, checked 2026-11-30.
- **Fidelity level (D-003):** arcade mechanics 1:1; the documented arcade
  *bugs* are fixed (section 12). Intentional mechanics such as cornering,
  no-up zones, tunnel slowdown and forced reversals are kept.
- Values marked **(est.)** are not in the source. They live as named constants
  in `config/constants.py`, are listed in section 14, and may be tuned by feel.
  Never invent other numbers: if something is missing, add it to section 14
  as (est.) and note it in `docs/memory/STATE.md`.

## 0 Units and conventions

- **Tick:** the simulation advances in fixed ticks of 1/60 s. `seconds × 60 = ticks`.
- **Screen:** 224 × 288 px = 28 × 36 tiles of 8 × 8 px. Tile `(col, row)`,
  col 0 = left, row 0 = top. Rows 0–2 and 34–35 are HUD, rows 3–33 are the maze.
- **Maze file rows** (`data/maze_classic.txt`, 31 rows) map to screen rows `+3`.
  All coordinates in this document are **screen** tiles/pixels.
- **Actor position** is an integer pixel `(x, y)` = the actor's tile-center
  point. The center point of tile `(c, r)` is pixel `(8c + 3, 8r + 4)`.
  An actor's tile is `(x // 8, y // 8)`.
- **Speed** is a percentage of 100 % = 75.75757625 px/s
  = 1.2626262708 px/tick at 60 Hz. `px_per_tick = pct / 100 × 75.75757625 / 60`.
- **Sub-pixel movement:** each actor keeps a fractional accumulator, adds its
  `px_per_tick` every tick and moves in **1-pixel steps** while the accumulator
  is ≥ 1. Every 1-px step runs the tile-center and turn logic, so a center can
  never be skipped.
- **Distance** for ghost targeting is squared Euclidean distance between tile
  coordinates (no square root, no pixels).
- **Direction order** used for tie-breaks: `UP, LEFT, DOWN, RIGHT`.
  Clockwise order (frightened fallback): `UP, RIGHT, DOWN, LEFT`.

## 1 Maze

### 1.1 Layout file

`src/pacman/data/maze_classic.txt`: 31 rows × 28 columns.

| Char | Meaning |
|---|---|
| `#` | wall (also used for unreachable areas outside the maze) |
| `.` | corridor with a dot (240 total) |
| `o` | corridor with an energizer (4 total) |
| ` ` | corridor without a pellet |
| `T` | tunnel corridor (no pellet, ghosts slow down) |
| `-` | ghost-house door (ghosts only, see 1.4) |
| `H` | ghost-house interior (ghosts only) |

Screen rows 0–2 and 34–35 (HUD) are treated as walls.

### 1.2 Key locations

| What | Pixel (x, y) | Tile | Notes |
|---|---|---|---|
| Player start | (111, 212) | (13, 26) | facing LEFT, between tiles 13 and 14 visually |
| Chaser start / house exit point | (111, 116) | (13, 14) | facing LEFT |
| House slot center | (111, 140) | (13, 17) | ambusher starts here, facing DOWN |
| House slot left | (95, 140) | (11, 17) | flanker starts here, facing UP |
| House slot right | (127, 140) | (15, 17) | shy starts here, facing UP |
| Door tiles | — | (13, 15), (14, 15) | |
| Bonus item | (111, 164) | (13, 20) | also the row for READY! / GAME OVER text |

### 1.3 Special zones

- **Tunnel:** row 17. Tunnel tiles are cols 0–5 and 22–27, plus 2 hidden
  tiles beyond each edge (cols −2, −1 and 28, 29). The virtual row is 32 tiles
  (256 px) wide: x wraps within `[-16, 240)`. Ghosts on any tunnel tile use
  tunnel speed (5.5). The player is not slowed.
- **No-up tiles:** (12, 14), (15, 14), (12, 26), (15, 26). A ghost in
  scatter or chase mode may not *choose* UP at these tiles. The restriction
  does not apply to frightened ghosts or eyes.
- **Ghost house:** interior tiles marked `H`, door tiles marked `-`.

### 1.4 Passability

- Player: any corridor tile (`.`, `o`, ` `, `T`). Never walls, door or house.
- Ghosts outside the house: corridor tiles only; the door is closed to them.
- Ghosts leaving the house and eyes entering it follow the fixed paths in 9.6
  and 9.1 and may pass the door and interior.

## 2 Timing and game flow

### 2.1 Tick order

Every PLAYING tick runs in this order (deterministic):

1. Read the input intent.
2. Advance timers: fright timer, or the scatter/chase timer when no fright (7).
3. Move the player, unless he is in an eating pause (4.5). Eat the pellet on his tile.
4. Ghost-house release logic (9.3–9.5).
5. Move each ghost in personality order: chaser, ambusher, flanker, shy.
6. Resolve collisions (10).
7. Bonus item timer and pickup (11.3), Elroy update (6.6).
8. Emit the tick's domain events.

### 2.2 Phases

| Phase | What happens | Duration |
|---|---|---|
| READY (new game) | maze and READY! shown; actors appear for the second half | 240 ticks (est.) |
| READY (new life / new level) | READY! shown, actors in start positions | 120 ticks (est.) |
| PLAYING | tick order 2.1 | until an event below |
| GHOST_EATEN | everything freezes, the eaten ghost is replaced by its points, player hidden | 60 ticks (est.) |
| DYING | freeze with ghosts visible, then ghosts hidden and death animation | 60 + 90 ticks (est.) |
| LEVEL_CLEAR | freeze, then the maze flashes 4 times | 60 + 96 ticks (est.) |
| GAME_OVER | GAME OVER text on row 20 | 180 ticks (est.), then title |

- **New life:** pellets stay eaten; actors return to start positions; the
  global house counter is enabled (9.4); Elroy is suspended (6.6); the RNG is
  re-seeded (8.2); any bonus item disappears.
- **New level:** pellets reset, level spec (3) applied, house personal counters
  reset, RNG re-seeded, mode schedule restarts, bonus item removed.

### 2.3 Level counter

Levels start at 1 and are unbounded (no level-256 overflow, see 12). Every
level ≥ 21 uses the `21+` row of the level table.

## 3 Level table

### 3.1 Speeds, Elroy and fright

Speeds in % (see 0). `E1`/`E2` = Elroy 1/2: pellets remaining that trigger
it and its speed. `—` = no fright on that level (energizers still force a
reversal, 8.1).

| Lvl | Player | Ghost | Tunnel | E1 dots | E1 % | E2 dots | E2 % | Fright player | Fright ghost | Fright s | Flashes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 80 | 75 | 40 | 20 | 80 | 10 | 85 | 90 | 50 | 6 | 5 |
| 2 | 90 | 85 | 45 | 30 | 90 | 15 | 95 | 95 | 55 | 5 | 5 |
| 3 | 90 | 85 | 45 | 40 | 90 | 20 | 95 | 95 | 55 | 4 | 5 |
| 4 | 90 | 85 | 45 | 40 | 90 | 20 | 95 | 95 | 55 | 3 | 5 |
| 5 | 100 | 95 | 50 | 40 | 100 | 20 | 105 | 100 | 60 | 2 | 5 |
| 6 | 100 | 95 | 50 | 50 | 100 | 25 | 105 | 100 | 60 | 5 | 5 |
| 7 | 100 | 95 | 50 | 50 | 100 | 25 | 105 | 100 | 60 | 2 | 5 |
| 8 | 100 | 95 | 50 | 50 | 100 | 25 | 105 | 100 | 60 | 2 | 5 |
| 9 | 100 | 95 | 50 | 60 | 100 | 30 | 105 | 100 | 60 | 1 | 3 |
| 10 | 100 | 95 | 50 | 60 | 100 | 30 | 105 | 100 | 60 | 5 | 5 |
| 11 | 100 | 95 | 50 | 60 | 100 | 30 | 105 | 100 | 60 | 2 | 5 |
| 12 | 100 | 95 | 50 | 80 | 100 | 40 | 105 | 100 | 60 | 1 | 3 |
| 13 | 100 | 95 | 50 | 80 | 100 | 40 | 105 | 100 | 60 | 1 | 3 |
| 14 | 100 | 95 | 50 | 80 | 100 | 40 | 105 | 100 | 60 | 3 | 5 |
| 15 | 100 | 95 | 50 | 100 | 100 | 50 | 105 | 100 | 60 | 1 | 3 |
| 16 | 100 | 95 | 50 | 100 | 100 | 50 | 105 | 100 | 60 | 1 | 3 |
| 17 | 100 | 95 | 50 | 100 | 100 | 50 | 105 | — | — | — | — |
| 18 | 100 | 95 | 50 | 100 | 100 | 50 | 105 | 100 | 60 | 1 | 3 |
| 19 | 100 | 95 | 50 | 120 | 100 | 60 | 105 | — | — | — | — |
| 20 | 100 | 95 | 50 | 120 | 100 | 60 | 105 | — | — | — | — |
| 21+ | 90 | 95 | 50 | 120 | 100 | 60 | 105 | — | — | — | — |

The source also lists lower "dot-eating" speeds for the player. Those are the
*effect* of the eating pauses in 4.5 and must not be applied separately (D-007).

### 3.2 Bonus items

Item kinds are generic tiers; the theme decides what they look like.

| Levels | Kind (tier) | Points |
|---|---|---|
| 1 | `CHERRY` (1) | 100 |
| 2 | `STRAWBERRY` (2) | 300 |
| 3–4 | `PEACH` (3) | 500 |
| 5–6 | `APPLE` (4) | 700 |
| 7–8 | `GRAPES` (5) | 1000 |
| 9–10 | `STARSHIP` (6) | 2000 |
| 11–12 | `BELL` (7) | 3000 |
| 13+ | `KEY` (8) | 5000 |

## 4 Player movement

### 4.1 Input and buffering

The latest direction key pressed becomes the *desired* direction and stays
buffered until it can be taken (or another key replaces it). Releasing keys
does not clear it.

### 4.2 Walls and stopping

The player keeps moving in his current direction until the tile ahead in that
direction is not passable; he then stops exactly on his tile-center point and
stays stopped until a passable direction is desired.

### 4.3 Reversing

Reversing (desired direction = opposite of current) is allowed at any pixel
and takes effect immediately.

### 4.4 Cornering (pre-turn and post-turn)

When the desired direction is perpendicular to the current one and the tile
next to the player's **current tile** in the desired direction is passable,
the player turns immediately, at any pixel of his current tile:

- He now faces the new direction and moves 1 px along it for each px of
  movement, **and** also moves 1 px per step along the old axis toward the
  tile's center line until he is on it (diagonal movement, effectively double
  speed while cutting the corner).
- Once on the center line he continues straight in the new direction.

Because the center point is (3, 4) inside a tile, this yields the source's
numbers: entering a tile from the left gives 3 pre-turn and 4 post-turn
pixels, entering from the right gives 4 and 3. Ghosts never corner; they turn
only at tile centers.

### 4.5 Eating pauses

When the player's tile contains a pellet he eats it on that tick. He then
skips movement for **1 tick** after a dot or **3 ticks** after an energizer.
Ghosts keep moving during these pauses.

### 4.6 Speed

Normal speed from 3.1, or the fright player speed while a fright is active.

## 5 Ghost navigation (all personalities)

### 5.1 Decision point and look-ahead

A ghost decides one tile in advance. When it **enters** a new tile `T` moving
in direction `d`, it looks at the next tile `N = T + d` and decides the
direction it will take when it reaches the center of `N`. At the center of `N`
it turns to that planned direction (and plans again on entering the next tile).

### 5.2 Choosing a direction toward a target

From tile `N`, consider each direction in tie-break order `UP, LEFT, DOWN, RIGHT`,
skipping any that is (a) the reverse of the ghost's current direction,
(b) blocked (not passable), or (c) UP on a no-up tile in scatter/chase (1.3).
For each remaining direction take the tile next to `N` in that direction and
compute its squared distance to the ghost's **target tile**. Pick the smallest;
ties go to the earlier direction in the order. Target tiles may be off-screen
or inside walls; that is fine.

### 5.3 Restrictions

- Ghosts never reverse on their own; only forced reversals (5.4) reverse them.
- In frightened mode the direction is random (8.2), not target-based.

### 5.4 Forced reversals

The game orders every ghost outside the house to reverse when the mode changes
scatter→chase, chase→scatter, scatter→frightened or chase→frightened.
Frightened→scatter/chase does **not** reverse. The reversal takes effect when
the ghost enters its next tile (it re-plans with the reversed direction).
Ghosts inside the house do not reverse; instead they remember that a mode
change happened (9.6).

### 5.5 Ghost speed

Pick the first rule that applies:

1. Eyes (eaten): 160 % (est.).
2. In the house or leaving it: 50 % (est.).
3. On a tunnel tile: tunnel speed (3.1).
4. Frightened: fright ghost speed (3.1).
5. Chaser in Elroy 2 / Elroy 1: Elroy speed (6.6).
6. Otherwise: ghost speed (3.1).

## 6 Personalities and targets

Each ghost has a **scatter target** (fixed) and a **chase target** (computed
from the player). In scatter mode it uses the scatter target, in chase mode
the chase target. "Player tile" and "player direction" are his current tile
and facing. "N tiles ahead" means N tiles from the player's tile in his
facing direction (bug-fixed: UP is straight up, see 12).

### 6.1 Scatter targets

| Ghost | Scatter target tile |
|---|---|
| Chaser | (25, 0) |
| Ambusher | (2, 0) |
| Flanker | (27, 35) |
| Shy | (0, 35) |

### 6.2 Chaser

Chase target = the player's tile.

### 6.3 Ambusher

Chase target = 4 tiles ahead of the player.

### 6.4 Flanker

Take the pivot tile 2 tiles ahead of the player. Chase target = pivot +
(pivot − chaser's tile), i.e. the vector from the chaser to the pivot,
doubled, starting at the chaser.

### 6.5 Shy

If the squared distance between the shy ghost's tile and the player's tile is
≥ 64 (8 tiles or more), chase target = the player's tile. Otherwise chase
target = its scatter target (0, 35).

### 6.6 Elroy (chaser upgrade)

- When pellets remaining ≤ `E1 dots` (3.1) the chaser enters Elroy 1; at
  ≤ `E2 dots` it enters Elroy 2. Elroy changes its speed (5.5).
- While in Elroy (1 or 2), the chaser uses its **chase** target even during
  scatter mode.
- After the player loses a life, Elroy is suspended (normal speed and
  scatter behaviour) until the shy ghost starts leaving the house; then it
  resumes based on pellets remaining.

## 7 Scatter/chase schedule

Global mode timer, in seconds, alternating starting with scatter. The timer
is paused while a fright is active and resumes afterwards.

| Phase | Level 1 | Levels 2–4 | Levels 5+ |
|---|---|---|---|
| Scatter | 7 | 7 | 5 |
| Chase | 20 | 20 | 20 |
| Scatter | 7 | 7 | 5 |
| Chase | 20 | 20 | 20 |
| Scatter | 5 | 5 | 5 |
| Chase | 20 | 1033 | 1037 |
| Scatter | 5 | 1/60 (1 tick) | 1/60 (1 tick) |
| Chase | forever | forever | forever |

Every change between scatter and chase forces a reversal (5.4), including the
1-tick scatter. The schedule restarts from its first scatter phase at the
start of every level and whenever a life is lost.

## 8 Frightened mode

### 8.1 Trigger and effects

Eating an energizer starts (or restarts) a fright lasting the level's fright
time (3.1):

- Every ghost in scatter/chase is forced to reverse (5.4) and becomes
  frightened. Ghosts in the house become frightened too but stay inside until
  released. Eyes are unaffected.
- The ghost-eaten combo resets (8.4).
- The player uses fright speed; frightened ghosts use fright ghost speed.
- On levels with no fright (`—`), ghosts only reverse; nothing else changes.

### 8.2 Random direction choice

At each decision (5.1) a frightened ghost picks a random starting direction
from the clockwise list `UP, RIGHT, DOWN, LEFT` using the game RNG. If that
direction is blocked or is the reverse, it tries the next one clockwise, and
so on. No-up tiles are ignored. The RNG is re-seeded with the same fixed seed
at the start of every level and after every life lost, so play is
reproducible (patterns work).

### 8.3 Duration and flashing

Fright lasts `fright s × 60` ticks. During the last `flashes × 14` ticks
(est.) frightened ghosts flash (7 ticks alternate look, 7 ticks normal
frightened look, est.). When the timer ends, surviving frightened ghosts
return to the current scatter/chase mode without reversing.

### 8.4 Eating ghosts

Touching a frightened ghost eats it: 200, 400, 800, 1600 points for the 1st
to 4th ghost of the same energizer. The game enters GHOST_EATEN (2.2) for 60
ticks showing the points where the ghost was, then the ghost becomes eyes (9.1).

## 9 Eyes and the ghost house

### 9.1 Eyes returning

An eaten ghost becomes eyes: it navigates with 5.2 toward target tile
(13, 14) at eyes speed, ignoring no-up tiles. When it is on row 14 at
x = 111 it enters the house: straight down to y = 140, then sideways to its
own slot (chaser and ambusher: center, flanker: left, shy: right). There it
revives (no longer frightened). The chaser leaves again at once (9.6); the
others become waiting ghosts under the release rules 9.3–9.5, which usually
release them at once because their personal counters already reached
their limits.

### 9.2 Waiting in the house

Ghosts waiting in the house bounce up and down around y = 140 (cosmetic,
±4 px est.) until released.

### 9.3 Release: personal dot counters

The house releases ghosts in preference order ambusher, flanker, shy. Only
the most-preferred ghost still waiting has its counter active; each pellet
eaten adds 1 to it. Whenever the active counter is ≥ that ghost's limit, the
ghost is released (immediately, if it was already reached) and the next
waiting ghost's counter becomes active. Counters reset at the start of each
level (not on life lost).

| Ghost | Level 1 | Level 2 | Level 3+ |
|---|---|---|---|
| Ambusher | 0 | 0 | 0 |
| Flanker | 30 | 0 | 0 |
| Shy | 60 | 50 | 0 |

The chaser starts outside and never waits at level start.

### 9.4 Release after a life is lost: global counter

After a life is lost the personal counters are paused (keep their values)
and a global counter starts at 0, counting pellets eaten. Release the
ambusher when it equals 7, the flanker at 17 and the shy ghost at 32 (each
only if still waiting). At 32 the global counter is switched off and reset,
and personal counters resume (bug fix, see 12).

### 9.5 Release: idle timer

A timer counts ticks since the last pellet was eaten. When it reaches 4 s
(240 ticks) on levels 1–4 or 3 s (180 ticks) on levels 5+, the most-preferred
waiting ghost is released and the timer restarts. Eating a pellet resets it.

### 9.6 Leaving the house

A released ghost moves sideways to x = 111, then straight up to y = 116
(the exit point), at in-house speed. It then becomes active in the current
mode facing LEFT, or facing RIGHT if the scatter/chase mode changed at least
once while it was inside.

## 10 Collisions

Collision is tile-based: after all movement in a tick, any ghost whose tile
equals the player's tile collides with him. Also, if the player and a ghost
swapped tiles during the tick (player's previous tile = ghost's tile and
ghost's previous tile = player's tile) they collide (bug fix, see 12).
Resolve in personality order:

- Frightened ghost → eaten (8.4).
- Scatter/chase ghost → the player dies (DYING, 2.2); stop resolving.
- Eyes, entering or waiting in the house → no effect.

## 11 Scoring, lives and the bonus item

### 11.1 Points

Dot 10, energizer 50, ghosts 200/400/800/1600 (8.4), bonus item per 3.2.

### 11.2 Lives and extra life

The game starts with 3 lives (1 in play, 2 in reserve). One extra life is
awarded the first time the score reaches 10,000. The high score is kept for
the session (no saving to disk yet, see 13).

### 11.3 Bonus item

- Appears at (111, 164) when the pellets eaten this level reach 70 and again
  at 170 (dots and energizers both count).
- Stays for a random 9–10 s: `540 + rng.randrange(60)` ticks.
- Eaten when the player's tile is (13, 20): points per 3.2, the points are
  shown there for 120 ticks (est.).
- Removed when it expires, when the player dies (est.) or when the level ends.
- The HUD shows the items of the last 7 levels, newest on the right.

## 12 Bug fixes (deliberate deviations from the arcade)

| Arcade bug | Our behaviour |
|---|---|
| "N tiles ahead" when the player faces UP also shifts N tiles left (ambusher, flanker pivot) | Straight up only (6.3, 6.4) |
| Player and ghost swapping tiles in one tick pass through each other | Swap counts as a collision (10) |
| Global house counter never switches off if the shy ghost already left before 32, trapping ghosts | Switches off at 32 regardless (9.4) |
| Level 256 split screen (level counter overflow) | Unbounded level counter (2.3) |

## 13 Out of scope (for now)

Attract/demo mode, intermission cutscenes, coin/credit screen, 2-player
mode, cabinet setting switches, saving the high score to disk. They can be
added later as new tasks.

## 14 Values not in the source (est.)

| Constant | Value | Used in |
|---|---|---|
| `READY_NEW_GAME_TICKS` | 240 | 2.2 |
| `READY_TICKS` | 120 | 2.2 |
| `GHOST_EATEN_FREEZE_TICKS` | 60 | 2.2, 8.4 |
| `DEATH_FREEZE_TICKS` / `DEATH_ANIMATION_TICKS` | 60 / 90 | 2.2 |
| `LEVEL_CLEAR_FREEZE_TICKS` / `MAZE_FLASH_TICKS` | 60 / 96 | 2.2 |
| `GAME_OVER_TICKS` | 180 | 2.2 |
| `EYES_SPEED_PCT` | 160 | 5.5 |
| `HOUSE_SPEED_PCT` | 50 | 5.5, 9.6 |
| `FRIGHT_FLASH_TICKS_PER_FLASH` | 14 | 8.3 |
| `HOUSE_BOUNCE_PX` | 4 | 9.2 |
| `BONUS_POINTS_DISPLAY_TICKS` | 120 | 11.3 |
| `ENERGIZER_BLINK_TICKS` | 10 | rendering only |
| `ONE_UP_BLINK_TICKS` | 16 (est.) | rendering only; the 1UP label is hidden on alternate 16-tick phases |
| `RNG_SEED` | any fixed int | 8.2 |

All values above were play-tested and kept by the user (2026-12-08, D-049).

Presentation-only (est.) values that live next to the code using them, not in
`config/constants.py` (D-049):

| Constant | Value | Where |
|---|---|---|
| `SIREN_LEVEL_LIMITS` | ≤20 → 5, ≤60 → 4, ≤100 → 3, ≤160 → 2 (pellets left → siren level; otherwise 1) | `audio/sound_manager.py` |
| `PROMPT_BLINK_TICKS` | 30 | `scenes/title_scene.py` |

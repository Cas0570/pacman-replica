# P0 — Foundation

### T001 — Bootstrap and verify the toolchain
**Needs:** — · **Spec:** CONVENTIONS 1

**Goal:** a working dev environment on the user's machine, no game code.

**Do:**
- `uv sync`, then `uv run python tools/check.py`.
- Confirm `uv run python -c "import pygame; print(pygame.version.ver)"` works.
- Run `uv run python tools/doc.py next` and `tools/doc.py toc mechanics`.
- Only if a tool config is broken: fix it and log a decision.

**Done when:**
- [x] Quality gate passes.
- [x] pygame-ce imports; Python and pygame-ce versions are written in STATE.md "Environment".
- [x] `uv.lock` exists (the user commits it with this task).

### T002 — Directions and positions
**Needs:** T001 · **Spec:** MECHANICS 0 · ARCHITECTURE 4.1

**Goal:** the value objects every other module uses.

**Files:** `core/direction.py`, `core/geometry.py`, tests in `tests/core/`.

**Done when:**
- [x] `Direction` enum (UP, LEFT, DOWN, RIGHT) with `dx`, `dy`, `opposite`, `is_horizontal`.
- [x] `TIE_BREAK_ORDER` and `CLOCKWISE_ORDER` constants (MECHANICS 0).
- [x] Frozen, slotted `TilePos` with `step(direction, n=1)`, `distance_sq`, `center`.
- [x] Frozen, slotted `PixelPos` with `tile` (floor division, so x = −13 → col −2).
- [x] Tests cover center = (8c + 3, 8r + 4) and negative (tunnel) coordinates.

### T003 — Timers, RNG and the fixed-step clock
**Needs:** T001 · **Spec:** MECHANICS 0, 7, 8.2 · ARCHITECTURE 5

**Files:** `core/timer.py`, `core/rng.py`, `core/fixed_step.py`, tests in `tests/core/`.

**Done when:**
- [x] `seconds_to_ticks(s)` rounds to whole ticks: 1/60 → 1, 7 → 420, 1033 → 61980.
- [x] `TickTimer(duration_ticks)`: `tick()`, `expired`, `remaining`, `pause()`, `resume()`, `restart(duration)`; expires on exactly the N-th tick.
- [x] `GameRng(seed)`: `randrange(n)`, `reseed()` returns to the start of the same sequence.
- [x] `FixedStepper(tick_rate=60, max_steps=5)`: `advance(elapsed_s) -> int` keeps the remainder between calls and caps runaway frames.

### T004 — Event bus, domain enums and domain events
**Needs:** T002 · **Spec:** ARCHITECTURE 4.1, 6

**Files:** `core/events.py`, `domain/enums.py`, `domain/events.py`, tests.

**Done when:**
- [x] `EventBus`: typed `subscribe(event_type, handler)`, `unsubscribe`, `publish(event)`; handlers run in subscription order.
- [x] `domain/enums.py`: `GhostId` (CHASER, AMBUSHER, FLANKER, SHY, in that order), `GhostMode` (SCATTER, CHASE), `PelletKind` (DOT, ENERGIZER), `BonusKind` (8 tiers, MECHANICS 3.2).
- [x] All events from ARCHITECTURE 6 as frozen dataclasses deriving from `DomainEvent`, with the fields audio and views need (e.g. `GhostEaten(ghost, points, position)`).

### T005 — Constants and the level table
**Needs:** T003, T004 · **Spec:** MECHANICS 3.1, 3.2, 7, 9.3, 9.5, 14

**Files:** `config/constants.py`, `domain/levels.py`, tests.

**Done when:**
- [x] `config/constants.py`: screen/tile sizes, `TICK_RATE = 60`, `BASE_SPEED_PX_PER_S = 75.75757625`, key locations (MECHANICS 1.2), scatter targets, no-up tiles, and every (est.) constant of MECHANICS 14, each with a `# MECHANICS x.y` comment.
- [x] Frozen `LevelSpec` with every column of MECHANICS 3.1 plus bonus kind/points; `fright_ticks == 0` where the table says `—`.
- [x] `level_spec(level)` works for any level ≥ 1 (21+ row reused), raises `ValueError` below 1.
- [x] `mode_schedule(level)` returns `(GhostMode, duration_ticks | None)` phases; `None` = forever.
- [x] `house_dot_limit(ghost, level)` and `house_idle_limit_ticks(level)`.
- [x] Tests spot-check levels 1, 4, 9, 17, 21, 256 and 10 000.

### T006 — App shell and main loop
**Needs:** T003 · **Spec:** ARCHITECTURE 5 · ASSETS 3.2

**Files:** `app.py`, `__main__.py`, `rendering/screen.py`, `scenes/scene.py`, `scenes/scene_manager.py`, a temporary `scenes/test_pattern_scene.py`.

**Done when:**
- [x] `uv run pacman` and `uv run python -m pacman` open a resizable window (default scale 3) showing a tile-grid test pattern; ESC or closing the window quits.
- [x] `VirtualScreen` draws to 224 × 288 and presents at the largest whole scale that fits up to 5×, letterboxed.
- [x] Loop uses `FixedStepper`; `Scene` is an ABC with `handle_event`, `update`, `draw`.
- [x] CLI: `--scale N`, `--seed N`, `--screenshot PATH --ticks N` (headless: runs N ticks, saves the virtual screen as PNG, exits 0).
- [x] Tests: scale/letterbox math, scene switching, and a subprocess screenshot run with the SDL dummy driver.

# P4 — Ghosts

### T401 — Ghost base class and navigation
**Needs:** T301, T004 · **Spec:** MECHANICS 5.1, 5.2, 5.3, 5.4 · ARCHITECTURE 4.2

**Files:** `domain/actors/ghosts/ghost.py`, `domain/actors/ghosts/navigation.py`, tests.

**Done when:**
- [ ] `navigation.choose_direction(maze, tile, current, target, *, block_up)` implements 5.2 (tie-break order, no reverse, blocked, no-up flag) as a pure function.
- [ ] `Ghost(Actor, ABC)`: look-ahead planning on entering a tile, turn at the next tile center (5.1); `request_reversal()` applied on the next tile (5.4).
- [ ] `target_tile(ctx)` template: scatter target in SCATTER, `chase_target(ctx)` (abstract) in CHASE.
- [ ] Tests on mini mazes: tie-breaks, never reversing voluntarily, no-up tiles, reversal timing.

### T402 — The four personalities
**Needs:** T401 · **Spec:** MECHANICS 6.1, 6.2, 6.3, 6.4, 6.5, 12

**Files:** `chaser.py`, `ambusher.py`, `flanker.py`, `shy.py` in `domain/actors/ghosts/`, plus a `create_ghosts()` factory.

**Done when:**
- [ ] Each class overrides only `chase_target` (and its scatter target).
- [ ] Parametrised tests for all four player directions, including UP going straight up (bug fixed, 12).
- [ ] Flanker vector maths tested with the chaser on several sides; shy boundary tested at squared distance 63 vs 64.

### T403 — Scatter/chase mode controller
**Needs:** T005 · **Spec:** MECHANICS 7, 5.4

**Files:** `domain/mode_controller.py`, tests.

**Done when:**
- [ ] `ModeController.tick() -> ModeChanged | None` follows `mode_schedule(level)`, including the 1-tick scatter on levels 2+.
- [ ] `pause()` / `resume()` for fright; `restart(level)` for new level and life lost.
- [ ] Tests: level 1 switches at ticks 420, 1620, 2040, 3240, 3540, 4740, 5040; level 5 schedule; pausing shifts the switch points.

### T404 — Ghosts in the world, ghost views and debug overlay
**Needs:** T402, T403, T303 · **Spec:** MECHANICS 2.1, 6.1, 7 · ASSETS 3.1 · ARCHITECTURE 4.5

**Files:** `domain/world.py`, `rendering/actor_views.py` (`GhostView`), `rendering/debug_overlay.py`.

**Done when:**
- [ ] The world moves four roaming ghosts in tick order 2.1 under the mode controller (temporary: all start at the exit point; no house or collisions yet).
- [ ] `GhostView` draws `ghost.<id>.move.<dir>` animations.
- [ ] F1 toggles `DebugOverlay`: each ghost's target tile as a coloured cross, current mode, tile grid.
- [ ] Screenshot with overlay attached to the review summary.

### T405 — Ghost state machine
**Needs:** T404 · **Spec:** MECHANICS 5.5, 9.2, 9.6 · ARCHITECTURE 4.3

**Files:** `domain/actors/ghosts/states.py`; `Ghost` delegates to its state.

**Done when:**
- [ ] `GhostState(ABC)` with `WaitingInHouse`, `LeavingHouse`, `Roaming`, `Frightened`, `Eyes`, `EnteringHouse` (Frightened/Eyes/EnteringHouse may be stubs that later tasks fill).
- [ ] Start positions per MECHANICS 1.2: chaser roaming, others waiting in their slots with the bounce.
- [ ] `release()` runs the exit path of 9.6, including LEFT/RIGHT exit memory when the mode changed while inside.
- [ ] Speed priority 5.5 (house, tunnel, normal) is tested.
- [ ] Temporary release rule in the world until T406 (e.g. one ghost every 4 s); remove it in T406.

### T406 — Ghost-house release rules
**Needs:** T405 · **Spec:** MECHANICS 9.3, 9.4, 9.5, 12

**Files:** `domain/ghost_house.py`, world wiring.

**Done when:**
- [ ] Personal counters (preferred ghost only, limits per level, kept on life lost, reset per level).
- [ ] Global counter after life lost: 7 / 17 / 32, switched off at 32 regardless (bug fix).
- [ ] Idle timer 240 / 180 ticks, reset by every pellet.
- [ ] `on_pellet_eaten()`, `tick()`, `on_life_lost()`, `restart_level(level)` return the ghosts to release.
- [ ] Tests for each rule and for the bug-fix scenario (shy ghost already out before 32).

### T407 — Frightened mode
**Needs:** T405 · **Spec:** MECHANICS 8.1, 8.2, 8.3, 4.6, 5.4

**Files:** `domain/fright.py` (`FrightController`), `Frightened` state, world wiring, frightened/flashing in `GhostView`.

**Done when:**
- [ ] Energizer starts or restarts the fright with the level duration; mode timer paused meanwhile; forced reversal.
- [ ] Random direction with clockwise fallback using the injected `GameRng` (8.2); no-up ignored.
- [ ] Flashing window per 8.3; levels with no fright only reverse.
- [ ] Events `FrightStarted`, `FrightFlashing`, `FrightEnded`; tests with a seeded RNG.

### T408 — Eaten ghosts: eyes and revival
**Needs:** T407, T406 · **Spec:** MECHANICS 8.4, 9.1, 5.5

**Files:** `Eyes` and `EnteringHouse` states, `ghost.eat()` API (collision wiring comes in T501).

**Done when:**
- [ ] Eyes navigate to (13, 14) at eyes speed, enter at x = 111, go down to their slot and revive.
- [ ] The chaser leaves at once; others become waiting ghosts under the house rules (9.1).
- [ ] Tests: eyes from several far tiles reach the house within a bounded number of ticks; revived ghosts are not frightened.

### T409 — Elroy
**Needs:** T406 · **Spec:** MECHANICS 6.6, 5.5

**Done when:**
- [ ] Elroy 1/2 from pellets remaining with level thresholds and speeds.
- [ ] In Elroy the chaser uses its chase target during scatter.
- [ ] `suspend_elroy()` on life lost; resumes when the shy ghost starts leaving the house.
- [ ] Tests for thresholds on levels 1 and 19, the scatter override and the suspension.

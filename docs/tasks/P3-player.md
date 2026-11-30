# P3 — Player

### T301 — Actor base class and tick context
**Needs:** T101, T005 · **Spec:** MECHANICS 0, 1.3 · ARCHITECTURE 4.2

**Files:** `domain/context.py`, `domain/actors/actor.py`, `tests/domain/actors/test_actor.py`.

**Done when:**
- [x] `TickContext` (frozen): maze, level spec, global mode, fright active, player tile and direction, chaser tile, pellets remaining. Fields can grow later.
- [x] `Actor(ABC)`: read-only `position`, `tile`, `direction`; `tick(ctx)` template method: `speed_pct(ctx)` (abstract) → name-mangled sub-pixel accumulator → 1-px steps, each calling the abstract hook `_step_pixel(ctx)`.
- [x] Protected helpers for subclasses: `_move_px(direction)`, `_is_at_tile_center()`, `_set_direction(direction)`; tunnel wrap per MECHANICS 1.3.
- [x] `reset(start, facing)`.
- [x] Tests with a minimal concrete subclass: at 80 % an actor moves exactly `floor(n × 1.0101…)` px in n ticks; tunnel wrap both ways.

### T302 — Player movement
**Needs:** T301 · **Spec:** MECHANICS 4.1, 4.2, 4.3, 4.4, 4.5, 4.6

**Files:** `domain/actors/player.py`, `tests/domain/actors/test_player.py`.

**Done when:**
- [ ] `set_desired(direction)` buffers input (4.1); stops on the tile center before a wall (4.2); instant reversal (4.3).
- [ ] Cornering exactly as 4.4: tests show 3 pre-turn / 4 post-turn px entering from the left and 4 / 3 from the right, diagonal movement until centred.
- [ ] `start_eating_pause(ticks)` skips movement for that many ticks (4.5).
- [ ] Speed from the level spec, fright speed while fright is active (4.6).
- [ ] All movement tests use small `Maze.from_rows` mazes.

### T303 — Player in a playable world
**Needs:** T302, T102, T203, T204 · **Spec:** MECHANICS 2.1, 4.5, 11.1 · ARCHITECTURE 4.4, 4.5

**Files:** `domain/world.py` (first version), `controls/keyboard.py`, `rendering/actor_views.py` (`PlayerView`), `scenes/play_scene.py` (first version).

**Done when:**
- [ ] `World.step(intent) -> list[DomainEvent]`: moves the player, eats pellets (events + eating pause), keeps a running score.
- [ ] `KeyboardController` maps arrows and WASD to an `Intent` (direction, pause, quit, debug toggle).
- [ ] `uv run pacman` starts in the maze: the player can be steered through the whole maze and tunnel and clear every pellet; score drawn top-left with `BitmapFont`.
- [ ] Tests: world step eats a pellet and emits `PelletEaten`; keyboard mapping with synthetic pygame events.

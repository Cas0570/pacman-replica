# ARCHITECTURE — how the code is organised

Class and method names below are the agreed design. Small signature changes
are fine; structural changes (new layer, moved responsibility, different
pattern) need a decision entry in `docs/memory/DECISIONS.md`.

## 1 Goals

1. Gameplay that matches `MECHANICS.md` exactly, provable by tests.
2. A domain layer that is pure Python: deterministic, no pygame, no clock, no files.
3. Clean OOP: abstraction (ABCs, Protocols), inheritance where behaviour is
   truly shared, encapsulation (private state, public read-only properties),
   polymorphism instead of `if kind == ...` chains.
4. Presentation fully replaceable through themes (art, font, sounds).
5. Small modules that a fresh Claude session can understand in one read.

## 2 Layers and dependency rules

Imports may only point to the packages listed. `tests/test_architecture.py`
enforces this table; update both together.

| Package | May import (besides itself and stdlib) | Must not import |
|---|---|---|
| `core` | — | pygame |
| `config` | core | pygame, random, time |
| `domain` | core, config | pygame, random, time, datetime |
| `controls` | core, config, pygame | — |
| `resources` | core, config, pygame | — |
| `data` | core, config, domain (replay files, D-063) | pygame |
| `rendering` | core, config, domain, resources, pygame | — |
| `audio` | core, config, domain, resources, pygame | — |
| `scenes` | everything above | `app` |
| `app.py`, `__main__.py` | everything | — |

Randomness enters the domain only through `core.rng.GameRng`, time only as
ticks.

## 3 Package map

Planned modules (created by the task listed). Tests mirror this tree under `tests/`.

```
src/pacman/
├── __main__.py                  python -m pacman                         T006
├── app.py                       App: window, main loop, CLI args          T006
├── core/
│   ├── direction.py             Direction enum, TIE_BREAK_ORDER, CLOCKWISE_ORDER   T002
│   ├── geometry.py              TilePos, PixelPos value objects                    T002
│   ├── timer.py                 TickTimer, seconds_to_ticks                        T003
│   ├── rng.py                   GameRng (seedable, re-seedable)                    T003
│   ├── fixed_step.py            FixedStepper (accumulator for the main loop)      T003
│   ├── intent.py                Intent (one tick of player input)                  T303
│   └── events.py                EventBus (typed publish/subscribe)                 T004
├── config/
│   ├── constants.py             screen, tiles, tick rate, (est.) constants         T005
│   └── settings.py              Settings dataclass + JSON persistence              T702
├── data/maze_classic.txt        maze layout (MECHANICS 1.1)                        done
├── domain/
│   ├── enums.py                 GhostId, GhostMode, PelletKind, BonusKind          T004
│   ├── events.py                DomainEvent dataclasses                            T004
│   ├── levels.py                LevelSpec, level_spec(level), schedules, limits    T005
│   ├── tile.py                  TileType enum                                      T101
│   ├── maze.py                  Maze                                               T101
│   ├── pellets.py               PelletField                                        T102
│   ├── context.py               TickContext (read-only view for actors)            T301
│   ├── actors/actor.py          Actor (ABC)                                        T301
│   ├── actors/player.py         Player(Actor)                                      T302
│   ├── actors/ghosts/ghost.py   GhostId, Ghost(Actor, ABC)                         T401
│   ├── actors/ghosts/chaser.py, ambusher.py, flanker.py, shy.py                    T402
│   ├── actors/ghosts/factory.py create_ghosts() → dict[GhostId, Ghost]             T402
│   ├── actors/ghosts/states.py  GhostState (ABC) and its subclasses                T405
│   ├── mode_controller.py       ModeController (scatter/chase schedule)           T403
│   ├── ghost_house.py           GhostHouse (release rules)                         T406
│   ├── fright.py                FrightController                                   T407
│   ├── collision.py             CollisionResolver                                  T501
│   ├── scoring.py               ScoreKeeper                                        T502
│   ├── bonus.py                 BonusItem                                          T503
│   ├── world.py                 World (aggregate, one PLAYING tick)               T303+
│   ├── game_phases.py           GamePhase (ABC) and its states (Ready, ...)        T504
│   ├── game_flow.py             GameFlow (owns World and the active phase)        T504
│   └── replay.py                InputRecorder, InputReplayer, world_state_hash     T703
├── controls/keyboard.py         KeyboardController → Intent                        T303
├── resources/
│   ├── manifest.py              ThemeManifest dataclasses + JSON validation       T201
│   └── theme.py                 Theme, ThemeLoader (pygame surfaces, sounds)      T201
├── rendering/
│   ├── screen.py                VirtualScreen (224×288, integer scaling)          T006
│   ├── sprite_sheet.py          SpriteSheet                                        T203
│   ├── animation.py             Animation                                          T203
│   ├── text.py                  BitmapFont                                         T203
│   ├── maze_view.py             MazeView, PelletView                               T204
│   ├── actor_views.py           PlayerView, GhostView, BonusView                   T303, T404
│   ├── hud_view.py              HudView, popups                                    T505
│   └── debug_overlay.py         DebugOverlay (targets, modes, tiles)               T404
├── audio/sound_manager.py       SoundManager (EventBus subscriber)                 T602
├── scenes/
│   ├── scene.py                 Scene (ABC)                                        T006
│   ├── scene_manager.py         SceneManager                                       T006
│   ├── title_scene.py           TitleScene                                         T701
│   └── play_scene.py            PlayScene                                          T303+
└── assets/themes/<name>/        local, gitignored themes (none tracked; tools/make_theme) T716
```

## 4 Class design

### 4.1 Value objects (core)

```text
class Direction(Enum):            # UP, LEFT, DOWN, RIGHT
    dx, dy, opposite, is_horizontal   # properties

@dataclass(frozen=True, slots=True)
class TilePos:
    col: int; row: int
    def step(self, direction: Direction, n: int = 1) -> TilePos: ...
    def distance_sq(self, other: TilePos) -> int: ...
    @property
    def center(self) -> PixelPos: ...          # (8c + 3, 8r + 4)

@dataclass(frozen=True, slots=True)
class PixelPos:
    x: int; y: int
    @property
    def tile(self) -> TilePos: ...
```

### 4.2 Actors (inheritance + template method)

```
Actor (ABC)                     position, direction, sub-pixel accumulator,
│                               tick(ctx): speed → 1-px steps → hooks
├── Player                      desired direction, cornering, eating pause
└── Ghost (ABC)                 id, scatter_target, state, planned direction,
    │                           target_tile(ctx) [template], chase_target(ctx) [abstract]
    ├── ChaserGhost             MECHANICS 6.2 + Elroy 6.6
    ├── AmbusherGhost           6.3
    ├── FlankerGhost            6.4
    └── ShyGhost                6.5
```

- `Actor.tick(ctx)` is the template method: ask `speed_pct(ctx)` (abstract),
  add to the accumulator, then for every whole pixel call the subclass hook
  that decides turning/centering and moves 1 px. Subclasses never touch the
  accumulator directly.
- `Ghost.target_tile(ctx)` returns the scatter target or `chase_target(ctx)`
  depending on mode (and Elroy). Personalities override **only**
  `chase_target` (and the chaser its Elroy hooks). No personality checks
  (`if self.id == ...`) outside the personality classes.
- Actors receive a read-only `TickContext` (maze, level spec, global mode,
  fright state, player tile and direction, chaser tile, pellets remaining,
  and the injected `GameRng` that frightened ghosts draw from).
  They never hold a reference to `World`.

### 4.3 Ghost states (State pattern)

```
GhostState (ABC)          speed_pct, step_pixel, plan (on entering a tile),
│                         target_tile, release, on_mode_change, on_energizer,
│                         on_fright_end, is_waiting, is_frightened, is_lethal,
│                         is_edible, can_use_door
├── WaitingInHouse        bounce; leaves when released            MECHANICS 9.2
├── LeavingHouse          fixed path to the exit point            9.6
├── Roaming               scatter/chase navigation                5, 6, 7
├── Frightened            random choice, edible                   8
├── Eyes                  fast return to the door                 9.1
└── EnteringHouse         down into the house, revive             9.1
```

The ghost delegates per-tick behaviour to its current state object; state
objects decide transitions (`ghost.change_state(...)`). The global
scatter/chase mode lives in `ModeController`, not in each ghost.

### 4.4 World and game flow

- `World` aggregates maze, pellets, player, ghosts, mode controller, fright
  controller, ghost house, bonus item, collision resolver and score keeper.
  `World.step(intent) -> list[DomainEvent]` runs exactly one PLAYING tick in
  the order of MECHANICS 2.1.
- `GameFlow` owns the `World` and the current `GamePhase` (State pattern:
  `Ready`, `Playing`, `GhostEatenFreeze`, `Dying`, `LevelClear`, `GameOver`).
  `GameFlow.tick(intent) -> list[DomainEvent]` advances one tick of whatever
  phase is active. Both live in `domain`, so the whole game is testable
  without pygame.

### 4.5 Presentation

- `PlayScene` owns a `GameFlow`, turns pygame events into an `Intent` through
  `KeyboardController`, calls `GameFlow.tick` once per fixed tick, publishes
  the returned events on the `EventBus`, and draws views onto the
  `VirtualScreen`.
- Views (`MazeView`, `PlayerView`, `GhostView`, `HudView`, `DebugOverlay`)
  read domain objects through public read-only properties and draw with the
  active `Theme`. They never mutate the domain.
- `SoundManager` subscribes to domain events on the `EventBus`.
- `GameViews` (rendering) bundles the views of one `GameFlow`; `PlayScene` and
  `ReplayScene` share it. `PlayScene` records each played tick with
  `InputRecorder`; the App saves finished or abandoned games through
  `data/replay_store.py` (`ReplayStore`, D-063), and `ReplayListScene` /
  `ReplayScene` play them back with `InputReplayer`.
- The App loads and saves the persistent high score through
  `data/high_score_store.py` (`HighScoreStore`, D-065): it seeds the shared
  `ScoreKeeper` at start and is written only when a game ends with a beaten high score.

## 5 Main loop

`App.run()`:

1. Poll pygame events → active scene `handle_event`.
2. `FixedStepper.advance(real_elapsed)` returns how many 1/60 s ticks to run
   (capped at 5 per frame to avoid a spiral of death).
3. Run `scene.update()` that many times.
4. `scene.draw(virtual_screen.surface)`, then `virtual_screen.present(window)`
   scales by the largest whole factor that fits, up to 5×, and letterboxes.
5. `display.flip()`; `clock.tick(60)` (or vsync).

CLI flags (T006): `--scale N` (capped at 5×), `--seed N`, `--screenshot PATH --ticks N`
(runs headless for N ticks, saves the virtual screen as PNG, exits; used by
Claude to check visuals).

## 6 Events

Domain events are frozen dataclasses in `domain/events.py`:
`PelletEaten`, `EnergizerEaten`, `FrightStarted`, `FrightFlashing`,
`FrightEnded`, `GhostEaten`, `GhostRevived`, `ModeChanged`, `PlayerDied`,
`LevelCleared`, `BonusSpawned`, `BonusEaten`, `BonusExpired`,
`ExtraLifeAwarded`, `GameOver`. The domain only *returns* events; the scene
publishes them on the `core.events.EventBus` for audio and visual effects.

## 7 Determinism

- No wall clock and no global `random` in the domain. `GameRng` is injected
  and re-seeded per MECHANICS 8.2.
- Iteration order is fixed (ghost personality order).
- Same seed + same per-tick inputs ⇒ same state. `domain/replay.py` records
  and replays intents per tick and hashes the game state (`world_state_hash`).
- `tests/domain/test_replay.py` holds a golden hash of a scripted 3000-tick
  level-1 run. Update it only for an intended gameplay change: run
  `uv run python -m tests.domain.test_replay`, paste the printed hash into
  `GOLDEN_HASH` and name the change in the task summary.

## 8 Errors and logging

- Use `logging` (`logger = logging.getLogger(__name__)`), never `print` in `src/`.
- Raise specific exceptions (`ThemeError`, `MazeFormatError`) with messages
  that say what is wrong and where.
- Bad theme or maze data fails fast at load time, not mid-game.

## 9 Testing strategy

- `tests/` mirrors `src/pacman/`. Domain tests are the bulk and need no pygame.
- Movement and AI tests use small hand-written mazes via `Maze.from_rows(...)`.
- Each rule in MECHANICS gets at least one test whose docstring or comment
  cites the section (`# MECHANICS 9.4`).
- Rendering/scene tests run headless (SDL dummy driver, see `tests/conftest.py`)
  and assert on surfaces or calls, not on pixels of the whole screen.
- `tests/test_architecture.py` enforces section 2; `tests/test_docs.py` keeps
  the task board and spec references consistent.

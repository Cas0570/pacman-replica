# P5 — Rules and game flow

### T501 — Collisions
**Needs:** T408 · **Spec:** MECHANICS 10, 12, 8.4

**Files:** `domain/collision.py`, world wiring.

**Done when:**
- [x] Same-tile check after all movement plus the swap check (pass-through bug fixed).
- [x] Resolution in personality order: frightened → eaten (`GhostEaten`), roaming → `PlayerDied` and stop, others ignored.
- [x] Tests: head-on swap collides, eyes pass through, two frightened ghosts on one tile both eaten in order.

### T502 — Scoring, lives and extra life
**Needs:** T501 · **Spec:** MECHANICS 11.1, 11.2, 8.4

**Files:** `domain/scoring.py` (`ScoreKeeper`), world wiring.

**Done when:**
- [x] Points for dots, energizers, ghosts (combo 200 → 1600, reset per energizer) and bonus items.
- [x] 3 lives; one `ExtraLifeAwarded` the first time the score reaches 10 000; session high score.
- [x] Tests for the combo across two energizers and the one-time extra life.

### T503 — Bonus item
**Needs:** T502 · **Spec:** MECHANICS 11.3, 3.2

**Files:** `domain/bonus.py` (`BonusItem`), `BonusView`.

**Done when:**
- [x] Spawns at 70 and 170 pellets eaten; lifetime `540 + rng.randrange(60)` ticks; eaten on tile (13, 20); `remove()` for death and level end.
- [x] Events `BonusSpawned`, `BonusEaten`, `BonusExpired`; tests with a seeded RNG.

### T504 — Game flow phases
**Needs:** T503, T409 · **Spec:** MECHANICS 2.2, 2.3, 7, 8.2, 6.6, 9.4 · ARCHITECTURE 4.4

**Files:** `domain/game_flow.py` (`GameFlow` and `GamePhase` states), `PlayScene` switched to `GameFlow`.

**Done when:**
- [x] Phases READY (new game / new life / new level), PLAYING, GHOST_EATEN, DYING, LEVEL_CLEAR, GAME_OVER with the durations of 2.2.
- [x] New life and new level apply every reset in 2.2 (positions, global counter, Elroy suspension, mode schedule restart, RNG re-seed, bonus removal, pellets on new level).
- [x] Unbounded level counter; level spec applied on each new level.
- [x] Domain tests drive whole sequences: death → READY → PLAYING; last pellet → LEVEL_CLEAR → level 2 spec; last life → GAME_OVER.

### T505 — HUD and on-screen text
**Needs:** T504 · **Spec:** MECHANICS 11.2, 11.3, 2.2 · ASSETS 3.2

**Files:** `rendering/hud_view.py`.

**Done when:**
- [x] Score and `HIGH SCORE` at the top, reserve lives bottom-left, the last 7 level bonus icons bottom-right.
- [x] `READY!` and `GAME OVER` on row 20; ghost points during GHOST_EATEN; bonus points popup.
- [x] Screenshot attached to the review summary.

### T506 — Death, level-clear and fright visuals
**Needs:** T505, T407 · **Spec:** MECHANICS 2.2, 8.3 · ASSETS 3.1

**Done when:**
- [ ] Player death animation in DYING with ghosts hidden after the freeze.
- [ ] Maze flash in LEVEL_CLEAR via `MazeView.set_flashing`.
- [ ] Frightened and flashing ghost looks synced with `FrightController`; eyes animation for eaten ghosts (eyes look already added in T501 feedback, D-041).

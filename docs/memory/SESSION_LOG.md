# SESSION LOG — newest first

Each entry ≤ 5 lines: date, task, what changed, anything the next session must know.
Past 15 entries, fold the oldest into one line each under "Archive".

## 2026-12-08 — T702 (review)
- Settings JSON (scale, fullscreen, volume, theme, key bindings) with logged fallbacks; F11 fullscreen; CLI overrides unsaved. Autouse conftest fixture isolates the settings path. 684 tests pass.

## 2026-12-08 — T701 feedback 2 (review)
- P is ignored during the READY! phase (unpausing always works). 670 tests pass.

## 2026-12-08 — T701 feedback (review)
- Sounds overlapped across scenes (shared theme Sound objects kept playing). Added `Scene.close()`, called by `SceneManager.switch`; PlayScene.close stops all sounds (`SoundPlayer.stop_all`). 669 tests pass.

## 2026-12-08 — T701 (review)
- `TitleScene`, `Scene.escape_quits`, PlayScene P pause + ESC/GAME_OVER `on_exit` to the title, App wires Title/Play with a shared ScoreKeeper. 668 tests pass.

## 2026-12-08 — T602 (review)
- `audio/sound_player.py` (`SoundPlayer` Protocol, `PygameSoundPlayer`) and `audio/sound_manager.py` (`SoundManager`: event one-shots, loop priority eyes > fright > siren 1-5, mute, volume); `Intent.mute_toggle` (M); PlayScene wires it; `App(audio=)` inits the mixer. 661 tests.

## 2026-12-08 — T601 (review)
- `tools/make_placeholder_sounds.py` synthesizes all 15 sounds (stdlib only, deterministic, loops whole-cycle); theme generator now delegates to it. `tests/resources/test_placeholder_sounds.py` checks format, lengths, loop joins.

## 2026-12-08 — T506 (review)
- `PlayerView.update_death(dying)` plays `player.death` (holds last frame); PlayScene drives it and `MazeView.set_flashing/update` from phase flags. Fright/eyes looks were already done (T407/T501). 626 tests.

## 2026-12-08 — T505 feedback (review)
- 1UP label now blinks: `HudView.draw(surface, tick)`, `ONE_UP_BLINK_TICKS` = 16 (est., MECHANICS 14), PlayScene passes its tick.

## 2026-12-08 — T505 (review)
- Marked T504 and T706 done. `HudView` (`rendering/hud_view.py`) replaces PlayScene's score text: labels, score, high score, reserve lives, last 7 level icons, READY!/GAME OVER on row 20, eaten-ghost points. Gate passed with 623 tests.

## 2026-12-08 — T706 (review)
- F2 toggles `world.invincible` via `Intent.invincible_toggle`; `CollisionResolver.resolve(invincible=)` skips lethal touches, frightened ghosts still eaten. Overlay shows " INVINCIBLE"; new game clears it. Gate passed with 616 tests.

## 2026-12-08 — T504 (review)
- Marked T503 done. `GameFlow` (`domain/game_flow.py`) runs `GamePhase` states in `domain/game_phases.py`: Ready (240/120), Playing, GhostEatenFreeze (60), Dying (60+90), LevelClear (60+96), GameOver (180) (D-044).
- World: `level_number`, `restart_life()`, `start_level(n)`, `eaten_ghosts`, `is_player_caught`; last pellet ends the tick, a caught player skips step 7. `factory.reset_ghosts`. PlayScene runs GameFlow (new game after GAME_OVER until T701). Gate passed with 610 tests.

## 2026-12-08 — T503 (review)
- Marked T502 done. `BonusItem` (`domain/bonus.py`, D-043): spawns at 70/170 eaten, lifetime 540 + randrange(60) from the world RNG, eaten on (13, 20), points shown 120 ticks, `remove()`/`reset(level)`.
- World step 7 runs `bonus.tick(player_tile)` then the spawn check on pellet ticks; `world.bonus`. `BonusView` in PlayScene. Gate passed with 591 tests.

## 2026-12-08 — T502 (review)
- Marked T501 done. `ScoreKeeper` (`domain/scoring.py`): score from events' `awarded_points`, 3 lives, one `ExtraLifeAwarded` at 10,000 per game, session high score kept by `new_game()` (D-042).
- World takes an optional `scores` and awards every tick's events after collisions; pellet points no longer added directly. Gate passed with 560 tests.

## 2026-12-08 — T501 feedback (review)
- User saw eaten ghosts drawn with their normal sprite. Added `GhostState.is_eyes`/`Ghost.is_eyes` (Eyes, EnteringHouse) and the `ghost.eyes.<dir>` clip in GhostView (D-041, pulled from T506).
- Quick re-release after revival is per MECHANICS 9.1/9.6 (chaser at once; others' personal counters are already at their limits). Gate passed with 548 tests.

## 2026-12-08 — T501 (review)
- Marked T409 done. `domain/collision.py`: `touches()` (same tile or swapped tiles) and `CollisionResolver` (personality order; edible → `eat()` + `GhostEaten`, lethal → `PlayerDied` and stop; waiting/eyes/entering ignored) with the per-energizer combo (D-040).
- World step 6 resolves after ghost movement using start-of-tick tiles; the energizer resets the combo. Score does not add ghost points yet (T502). Gate passed with 548 tests.

## 2026-12-08 — T409 (review)
- Marked T408 done. Elroy hooks on `Ghost` (`elroy_level`, `suspend_elroy`, `resume_elroy`, `roaming_speed_pct`), overridden by `ChaserGhost` from pellets remaining and the level's E1/E2 thresholds (D-039).
- Elroy keeps the chase target in scatter; Roaming uses `roaming_speed_pct` after the tunnel rule. `World.suspend_elroy()` (P5 calls it on life lost); releasing the shy ghost resumes it. Gate passed with 536 tests.

## 2026-12-08 — T408 (review)
- Marked T407 done. `ghost.eat()` turns a frightened ghost into `Eyes` (keeps the current turn, re-plans the next tile); Eyes enter on row 14 at x = 111; `EnteringHouse` goes down to y = 140, sideways to `ghost.house_slot`, then `ghost.revive()` → `WaitingInHouse` (D-038).
- World step 5 admits newly waiting ghosts to `GhostHouse.admit`, which now returns the chaser at once instead of raising. EnteringHouse moves at eyes speed (5.5 rule 1). Gate passed with 509 tests.

## 2026-12-08 — T407 (review)
- Marked T406 done. Added `domain/fright.py` (`FrightController`): start/restart, flashing window flashes x 14 (7 alternate + 7 normal), FrightStarted/Flashing/Ended; mode timer paused meanwhile (D-037).
- `Frightened` plans with `choose_random_direction` (clockwise fallback, no-up ignored) via `TickContext.rng`; house ghosts turn frightened in place; no-fright levels only reverse. `GhostView` draws the fright clips. Gate passed with 467 tests.

## 2026-12-08 — T406 (feedback 1)
- User saw the ambusher leave at once and doubted the flanker's 4 s idle release. Simulated World: ambusher tick 0 (level-1 limit 0), flanker on pellet 30 or 240 ticks after the last pellet, shy on pellet 90 or 240 ticks later. Matches MECHANICS 9.3/9.5; no code change.
- Added a world test for steady eating (flanker at 30, shy at 30 + 60 pellets). Gate passed with 397 tests.

## 2026-12-08 — T406 (review)
- Marked T405 done. Added `domain/ghost_house.py` (`GhostHouse`): personal counters, global counter 7/17/32 off at 32 regardless (bug fix 12), idle timer 240/180, `admit()` for T408 (D-036).
- World uses the house in tick step 4; temporary 4 s release rule removed; world tests now follow the real release ticks. Gate passed with 396 tests.

## 2026-12-08 — T405 (review)
- Marked T404 done. Added `ghosts/states.py`: `GhostState` + WaitingInHouse (bounce), LeavingHouse (9.6 path, LEFT/RIGHT memory), Roaming, stubs Frightened/Eyes/EnteringHouse; `Ghost` delegates speed, pixel step, plan, target (D-035).
- Factory starts ambusher/flanker/shy waiting; World releases one waiting ghost every 4 s (temporary, remove in T406). Gate passed with 369 tests.

## 2026-12-08 — T404 (review)
- Marked T403 done. World runs the mode controller and four ghosts from the exit point (MECHANICS 2.1 order, reversals on mode change), exposes `ghosts`, `mode`, `ghost_targets()` (D-034).
- Added `GhostView`, `DebugOverlay` (grid, target crosses, mode) toggled with F1 in `PlayScene`. Gate passed with 343 tests.

## 2026-12-08 — T403 (review)
- Marked T402 done. Added `domain/mode_controller.py` (`ModeController`) following `mode_schedule(level)` with pause/resume/restart (D-033).
- Tests cover level 1 switch ticks, level 5 and levels 2-4 1-tick scatter, pause shifting, restart. Gate passed with 332 tests.

## 2026-12-08 — T402 (review)
- Marked T401 done. Added the four personality classes (only `scatter_target` + `chase_target`) and `create_ghosts()` in `ghosts/factory.py` (D-032).
- Tests cover all four player directions (UP straight up, MECHANICS 12), flanker vector on several sides, shy 61/64 boundary (63 unreachable). Gate passed with 320 tests.

## 2026-12-08 — T401 (review)
- Marked T303 done. Added `navigation.choose_direction` / `neighbor` (tunnel wrap) and `Ghost(Actor, ABC)` with one-tile look-ahead, center turns and forced reversal at the next tile edge (D-031).
- Mini-maze tests cover tie-breaks, no voluntary reversal, no-up tiles and reversal timing. Quality gate passed with 280 tests.

## Archive

- 2026-12-08 — T303 (review): Marked T302 done and added `World`, `Intent`, `KeyboardController`, `PlayerView` and `PlayScene` (D-030). Quality gate passed with 255 tests.
- 2026-12-08 — Switch to Claude Code (no task): AGENTS.md → CLAUDE.md (D-028), GitHub MCP, `pygame-core` skill, per-task agents and routing table (D-029).
- 2026-12-01 — T302 (review): Marked T301 done and added buffered player movement, cornering, eating pauses and level-dependent speed. Quality gate passed with 227 tests.
- 2026-12-01 — T301 (review): Marked T204 done and added the frozen tick context and actor movement base. Quality gate passed with 212 tests.
- 2026-11-30 — T204 (review): Marked T203 done and added theme-driven maze outlines, level-clear flashes and live pellets. Quality gate passed with 206 tests.
- 2026-11-30 — T203 (review): Marked T202 done and added cached sprite frames, tick-driven clips and recolourable bitmap text. Quality gate passed with 204 tests.
- 2026-11-30 — T202 (review): Marked T201 done and shipped the generated geometric placeholder theme and 4x contact sheet; 15 silent WAVs. Quality gate passed with 191 tests.
- 2026-11-30 — T201 (review): Marked T102 done and added manifest validation, packaged theme loading and CLI selection. Quality gate passed with 191 tests.
- 2026-11-30 — T102 (review): Marked T101 done and added the pellet field with three domain tests. Quality gate passed with 184 tests.
- 2026-11-30 — T101 (review): Marked T006 done and added the maze model and seven domain tests. Quality gate passed with 181 tests.

- 2026-11-30 — T006 (review, feedback): Capped the startup scale and resized viewport at 5×. Quality gate passed with 174 tests.
- 2026-11-30 — T006 (review, feedback): Fit the startup window to a whole scale after the window manager clamps its size. Quality gate passed with 172 tests.
- 2026-11-30 — T006 (review): Added the resizable app shell, fixed-step scene loop, seeded test pattern and exact-tick PNG capture. Quality gate passed with 171 tests.
- 2026-11-30 — T005 (done): The user supplied the constants, level data and tests after a block on recreating arcade data (D-017). Quality gate passed with 162 tests.
- 2026-11-30 — T005 (blocked): Approved T004; T005 was blocked pending user-supplied level progression and maze positions.
- 2026-11-30 — T004 (review): Approved T003, added a typed event bus, four enums and 15 immutable domain events; dispatch uses the concrete type and a subscription snapshot. Quality gate passed with 111 tests.
- 2026-11-30 — T003 (review): Approved T002, added tick conversion, countdown timers, a seedable RNG and a fixed-step clock; fixed mypy narrowing by comparing timer state as a tuple. Quality gate passed with 89 tests.
- 2026-11-30 — T002 (review): Approved T001, added directions and positions, and corrected a board edit that matched T002 in the Needs column. Quality gate passed with 76 tests.
- 2026-11-30 — T001 (review): Synced dependencies and verified the lockfile, pygame-ce import, and docs CLI. Quality gate passed with 65 tests.
- 2026-11-30 — Scaffold (Claude): Created project instructions, specs, memory, task plan, package and tooling, initial maze data, initial tests, and decisions D-001…D-014.

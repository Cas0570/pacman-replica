# SESSION LOG — newest first

Each entry ≤ 5 lines: date, task, what changed, anything the next session must know.
Past 15 entries, fold the oldest into one line each under "Archive".

## T719 — save the high score on window close (2026-12-08)
- `App.run`'s `finally` calls `_save_high_score` (window close, Leave game, error); the shared keeper only changes in a real game, replays use their own, so no scene hand-off. Failed write: logged by the store, exit continues. D-065.

## T718 — theme template to the repo root (2026-12-08)
- `docs/theme_template/` -> `theme_template/`; `make_theme` loses `--template`/`write_template`/`TEMPLATE_FILES`; README says copy or read the folder; test checks the folder. D-064 amended; not shipped in the wheel.

## T717 — persistent high score, hand-edit proof (2026-12-08)
- `data/high_score_store.py` `HighScoreStore` (`load`/`save`), file `~/.pacman-replica/high_score.dat` (`settings.HIGH_SCORE_PATH`, redirected in conftest): version + salt + masked score + HMAC-SHA256, written as letters a-p. D-065.
- App seeds `ScoreKeeper(high_score=load())` and saves in `_leave_game` (game over / Escape) only when beaten; replays never touch it. Bad files -> 0, warning, moved to `.bad`.

## T716 — theme creator from one zip; placeholder removed (2026-12-08)
- `tools/make_theme.py` (zip -> local theme, `build` options in the manifest, `--template`), `docs/theme_template/`; placeholder theme and the four old tools deleted; all theme folders gitignored. D-064.
- Tests build `tests/support/synthetic_theme.py` per session (`ThemeLoader.use_root`); App exits with "No theme found ..." when none exists. Verified: user sources rebuild `original` identically (energizer now silence).

## T702 feedback — default keys restored (2026-12-08)
- `DEFAULT_KEY_BINDINGS` binds each direction to both arrow and WASD again (user: restore to both); the 9 failing tests pass.

## T505 feedback 3 — GAME  OVER with two spaces (2026-12-08)
- Restored two blank tiles per the user; margin test now >= 1 px (placeholder 2/3, original 5/4, centred within 1 px); D-058 amendment 1. Shots `t505-game-over-*.png`.

## T715 — replay recording, saving and playback (2026-12-08)
- PlayScene records ticks and hands games with input to App on game over/Escape; `data/replay_store.py` saves JSON in `~/.pacman-replica/replays/` (cap 50); `ReplayListScene` + `ReplayScene` (hash check). `GameViews` extracted from PlayScene. D-063 (data may import domain).

## T714 — settings screen and starting lives (2026-12-08)
- `scenes/settings_scene.py` (slider, lives icons, choosers, key rebinding, reset, back); `Settings.starting_lives` injected into ScoreKeeper/GameFlow/Recording; App applies and saves changed fields at once. D-062. Menu test now expects SettingsScene behind Settings.

## T713 — main menu and Escape flow (2026-12-08)
- `MenuScene`/`Button`, `ComingSoonScene`, App flow menu->title->game and Escape back; `escape_quits` removed; mouse mapped to logical pixels. D-061. Tests rewritten for the new flow.

## T712 — user's sounds in the local original theme (2026-12-08)
- `tools/make_original_sounds.py` (ffmpeg, trim, peak-normalise) + tests; D-060 widens D-050. Source folder was ~/Downloads/sounds. `energizer` keeps the placeholder.

## T711 feedback 4 — Enter at any moment (2026-12-08)
- Removed the PROMPT gate in `TitleScene.handle_event`; tests rewritten (every stage, both chases, no attract); docs and D-059 am. 3 updated.

## T711 feedback 3 — rows switch one by one, header up (2026-12-08)
- `NAMES_SECOND` switches the four rows 90 ticks apart (`ATTRACT_REPLACE_STEP_TICKS`), legend after the last; header row 5, ghost rows 7/10/13/16 (D-057 am. 10). Shots `T711c_*`.

## T711 feedback 2 — chase between list and legend, new order (2026-12-08)
- Chase on row 20, plays once; `TitleStage` timeline (names L1, legend, chase, names L2, legend, chase, prompt); Enter only at the prompt; D-057 am. 9. Shots `T711b_*` (placeholder in docs/screenshots, original in user_data/screenshots).

## T711 feedback — gate failure (2026-12-08)
- Cause: `_MESSAGES` GAME_OVER had gained a second space ("GAME  OVER", commit bedc62c), against D-058 (one blank tile). Failing theme was the placeholder (margin 2 px), not original. Restored one space; margins now 6/7 placeholder, 9/9 original. Gate PASS, 771 tests.

## T711 — title energizer chase (2026-12-08)
- New `rendering/attract_chase.py` (row 27, between legend rows 23-25 and prompt row 30), driven by TitleScene after the legend appears; D-059. Shots `T711_*`.

## T505 feedback 2 — red GAME OVER, centred (2026-12-08)
- Optional `text_red` colour (both themes), `BitmapFont.draw_at`, row-20 text pixel-centred in the corridor; tests measure walls (D-058). Shots `T505c_*`.

## T710 feedback 8 — static 1UP on the title (2026-12-08)
- Title 1UP no longer blinks (HUD still does); test + D-057 amendment 8. Shots `T710c_*`.

## Archive
- T710 feedback 7 — intro block one tile up (2026-12-08): header 6, ghost rows 8/11/14/17, legend 23/25; gap 4 rows; prompt row 30 unchanged.
- T710 feedback 6 — top rows, no 2UP in play, Enter waits (2026-12-08): Title header rows = HUD rows 0/1 (shared constants); HUD no longer draws 2UP; Enter ignored until PRESS ENTER shows. Tests and D-057 amendment 6 updated; hea...
- T710 feedback 5 — name column under H (2026-12-08): Every name starts under the header's H (col 8); original rows have no dash, English rows a `-` under the C (col 7). Sprites one tile left (cols 4-5), ghost b...
- T710 feedback 4 — dash, English layout, centred legend (2026-12-08): Leading `-` before names; English rows use spaces and start the nickname under the header's N (quote one tile left); original rows keep closing quote under M...
- T710 feedback 3 — list moved right (2026-12-08): header, sprites, names and legend shifted right by 3; `TWO_UP_COL` public in hud_view.
- T710 feedback 2 — 00, legend (2026-12-08): Title shows `00` under 1UP (HIGH SCORE blank at 0); header row 7, ghost rows 10/13/16/19; pellet legend (rows 24/26: theme `PelletView` sprites, `DOT_POINTS`....
- T710 feedback — line layout (2026-12-08): Header row 6 (was 5).
- T710 — title introduction and 2UP (2026-12-08): Optional manifest `attract` (D-057) read by `TitleScene` (sprite, name, nickname per ghost, language 1 then 2, then PRESS ENTER; `ATTRACT_*` est.
- T709 — original font and zip build (2026-12-08): `make_original_theme` takes a zip/folder (sprites.png + font.png), builds in a temp dir and swaps on success; font cut by block into `font.blocks` (D-056); `....
- T708 feedback 5 — blank unused original sprites (2026-12-08): `make_original_theme.py`: `used_rects`/`blank_unused` clear all sheet pixels outside manifest rects (D-055); rects unchanged.
- 2026-12-08 — T708 feedback 4 (review): Dot sheet cell is now a full 8x8 cell (offset [0, 0], 2x2 dot at pixels 3..4) in both themes; both generators updated, themes rebuilt (original from `~/Downl....
- 2026-12-08 — T708 feedback 3 (review): Dot and energizer are now sprites on `sprites.png` (manifest `pellet_sprites`, D-054 amended) for both themes; numeric `pellets` stays as fallback.
- 2026-12-08 — T708 feedback 2 (review): Measured: original dot is 2x2 at tile offset (3,3) (same as ours, centred in the 16 px corridor); the energizer is an 8x8 block with rows 4,6,8,8,8,8,6,4 (ou....
- 2026-12-08 — T505 feedback (review): HUD and title scene draw no HIGH SCORE number while the high score is 0; the 1UP score still shows "00" (drawing path split in HudView._draw_scores).
- 2026-12-08 — T708 feedback (review): Optional manifest keys `points` (score popup rects) and `player.round` (D-053): `PointsPopup` draws sprites, font fallback; `PlayerView.update_ready` shows t....
- 2026-12-08 — T708 (review): User saved the source sheet; `tools/make_original_theme.py` now builds maze walls (+24 px), sprites (source 16 px grid) and manifest.
- 2026-12-08 — T707 feedback (review): Placeholder theme gets a generated `maze.png` (D-051, `render_wall_art`); local theme moved to `assets/themes/original/` (gitignored, not in wheel), `local_r....
- 2026-12-08 — T707 (review): Local theme folder `local_themes/<name>` (gitignored, D-050) found first by `ThemeLoader`; optional `maze.png` = `Theme.maze_image` drawn by MazeView; missin....
- 2026-12-08 — T204 feedback 4 (review): Wall outline drawn `_WALL_INSET` (=1) px deeper into wall tiles: 10 px visible corridor, tile grid unchanged, dots/sprites stay centred.
- 2026-12-08 — T204 feedback 3 (review): Wall lines now on the wall tile's edge pixel (8 free px per corridor, dot 3..4 centred, sprite centre 3.5 matches); right-angle turns lose their corner pixel....
- 2026-12-08 — T204 feedback (review): Pellets/energizers centred on the visual 8x8 tile (not the actor centre offset 3,4); dot at +3,+3, energizer is a cached 8x8 circle.
- 2026-12-08 — T704 feedback (review): User kept every (est.) value.
- 2026-12-08 — T704 (review): `docs/memory/FIDELITY_AUDIT.md`: every MECHANICS section mapped to tests; 8 tests added (tunnel player speed, eyes ignore no-up, ghosts move during eating pa....
- 2026-12-08 — T703 (review): `domain/replay.py` (recorder, replayer, SHA-256 state hash) and a golden 3000-tick level-1 hash test (seeded random-walk script: 2 deaths, 2 energizers, 1 bo....
- 2026-12-08 — T702 (review): Settings JSON (scale, fullscreen, volume, theme, key bindings) with logged fallbacks; F11 fullscreen; CLI overrides unsaved.
- 2026-12-08 — T701 feedback 2 (review): P is ignored during the READY! phase (unpausing always works).
- 2026-12-08 — T701 feedback (review): Sounds overlapped across scenes (shared theme Sound objects kept playing).
- 2026-12-08 — T701 (review): `TitleScene`, `Scene.escape_quits`, PlayScene P pause + ESC/GAME_OVER `on_exit` to the title, App wires Title/Play with a shared ScoreKeeper.
- 2026-12-08 — T602 (review): `audio/sound_player.py` (`SoundPlayer` Protocol, `PygameSoundPlayer`) and `audio/sound_manager.py` (`SoundManager`: event one-shots, loop priority eyes > fri....
- 2026-12-08 — T601 (review): `tools/make_placeholder_sounds.py` synthesizes all 15 sounds (stdlib only, deterministic, loops whole-cycle); theme generator now delegates to it.
- 2026-12-08 — T506 (review): `PlayerView.update_death(dying)` plays `player.death` (holds last frame); PlayScene drives it and `MazeView.set_flashing/update` from phase flags.
- 2026-12-08 — T505 feedback (review): 1UP label now blinks: `HudView.draw(surface, tick)`, `ONE_UP_BLINK_TICKS` = 16 (est., MECHANICS 14), PlayScene passes its tick.
- 2026-12-08 — T505 (review): Marked T504 and T706 done.
- 2026-12-08 — T706 (review): F2 toggles `world.invincible` via `Intent.invincible_toggle`; `CollisionResolver.resolve(invincible=)` skips lethal touches, frightened ghosts still eaten.
- 2026-12-08 — T504 (review): Marked T503 done.
- 2026-12-08 — T503 (review): Marked T502 done.
- 2026-12-08 — T502 (review): ScoreKeeper scores events, 3 lives, one extra life at 10,000, session high score (D-042); 560 tests.
- 2026-12-08 — T501 feedback (review): `is_eyes` flag and eyes clip in GhostView (D-041); 548 tests.
- 2026-12-08 — T501 (review): CollisionResolver with swap check and per-energizer combo (D-040); 548 tests.
- 2026-12-08 — T409 (review): Elroy hooks on Ghost, overridden by ChaserGhost (D-039); 536 tests.
- 2026-12-08 — T408 (review): ghost.eat() → Eyes → EnteringHouse → revive; house.admit (D-038); 509 tests.
- 2026-12-08 — T407 (review): FrightController, Frightened random turns via TickContext.rng (D-037); 467 tests.
- 2026-12-08 — T406 (feedback 1): Release timing checked against MECHANICS 9.3/9.5, no code change; 397 tests.
- 2026-12-08 — T406 (review): GhostHouse counters, global counter, idle timer (D-036); 396 tests.
- 2026-12-08 — T405 (review): Ghost states (State pattern), Ghost delegates to its state (D-035); 369 tests.
- 2026-12-08 — T404 (review): World runs mode controller and ghosts; GhostView, DebugOverlay (D-034); 343 tests.
- 2026-12-08 — T403 (review): ModeController with pause/resume/restart (D-033); 332 tests.
- 2026-12-08 — T402 (review): Four ghost personalities and create_ghosts() (D-032); 320 tests.
- 2026-12-08 — T401 (review): navigation.choose_direction/neighbor and Ghost(Actor, ABC) (D-031); 280 tests.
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

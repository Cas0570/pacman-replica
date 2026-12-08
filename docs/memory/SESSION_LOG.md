# SESSION LOG — newest first

Each entry ≤ 5 lines: date, task, what changed, anything the next session must know.
Past 15 entries, fold the oldest into one line each under "Archive".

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

## T710 feedback 7 — intro block one tile up (2026-12-08)
- T710 feedback 7: intro block (header 6, ghost rows 8/11/14/17, legend 23/25) one tile up; gap is 4 rows; prompt row 30 unchanged. Shots `T710_gap_*.png`.

## T710 feedback 6 — top rows, no 2UP in play, Enter waits (2026-12-08)
- Title header rows = HUD rows 0/1 (shared constants); HUD no longer draws 2UP; Enter ignored until PRESS ENTER shows. Tests and D-057 amendment 6 updated; header block unmoved (gap now 5 rows).

## T710 feedback 5 — name column under H (2026-12-08)
- Every name starts under the header's H (col 8); original rows have no dash, English rows a `-` under the C (col 7). Sprites one tile left (cols 4-5), ghost block one row up (first row 9); legend unmoved.

## T710 feedback 4 — dash, English layout, centred legend (2026-12-08)
- Leading `-` before names; English rows use spaces and start the nickname under the header's N (quote one tile left); original rows keep closing quote under M. Legend unshifted: cols 10..17 centre it on 224 px.
- Pitfall: `rindex("N")` hit the second N of NICKNAME; use the last word's start (`rfind(" ") + 1`).

## T710 feedback 3 — list moved right (2026-12-08)
- Header, sprites, names, dashes and legend shifted right by 3 as one block: the A of NICKNAME is in the P column of 2UP (col 24; header starts col 7, M col 25). `TWO_UP_COL` is now public in hud_view and shared by the title. Shots `user_data/screenshots/t710_title_{original,placeholder}.png`.

## T710 feedback 2 — 00, legend (2026-12-08)
- Title shows `00` under 1UP (HIGH SCORE blank at 0); header row 7, ghost rows 10/13/16/19; pellet legend (rows 24/26: theme `PelletView` sprites, `DOT_POINTS`/`ENERGIZER_POINTS`, small `pts` glyphs when the font charset maps p/t/s, else `PTS`) at `legend_tick` (`ATTRACT_LEGEND_DELAY_TICKS` 30 est. after the last text); attract PRESS ENTER now row 30. Original font charset names the source's pts cells p/t/s ('.' ':' moved to blank cells). Shots `user_data/screenshots/t710_*_legend.png`.

## T710 feedback — line layout (2026-12-08)
- Header row 6 (was 5). Scene builds `NAME---"NICKNAME"` (`attract_dash_count`; manifest has plain text, validator rejects `"` and `/`); closing quote in column 22 under the header's last M; names start col 5, sprite col 2. `"` is now a required font glyph (original: cell row 2 col 12; placeholder: own glyph). Shots `user_data/screenshots/t710_original_late.png`.

## T710 — title introduction and 2UP (2026-12-08)
- Optional manifest `attract` (D-057) read by `TitleScene` (sprite, name, nickname per ghost, language 1 then 2, then PRESS ENTER; `ATTRACT_*` est. timings); `2UP` label in title and HUD; both theme generators write the section. Screenshots `docs/screenshots/T710_title_placeholder.png`, `user_data/screenshots/T710_title_original.png`.

## T709 — original font and zip build (2026-12-08)
- `make_original_theme` takes a zip/folder (sprites.png + font.png), builds in a temp dir and swaps on success; font cut by block into `font.blocks` (D-056); `BitmapFont` copies exact-colour blocks and warns once per unknown glyph. Local theme rebuilt from `~/Downloads/theme/{sprites,font}.png` (zip made in scratchpad). Screenshots `user_data/screenshots/t709_*.png`.

## T708 feedback 5 — blank unused original sprites (2026-12-08)
- `make_original_theme.py`: `used_rects`/`blank_unused` clear all sheet pixels outside manifest rects (D-055); rects unchanged. New `tests/resources/test_original_theme_tool.py`. Pixel check: 0 diffs in rects, 0 opaque outside.

## 2026-12-08 — T708 feedback 4 (review)
- Dot sheet cell is now a full 8x8 cell (offset [0, 0], 2x2 dot at pixels 3..4) in both themes; both generators updated, themes rebuilt (original from `~/Downloads/theme/sprites.png`), rendering pixel-identical. D-054 amended; test checks cell size, no overlap, transparency.

## 2026-12-08 — T708 feedback 3 (review)
- Dot and energizer are now sprites on `sprites.png` (manifest `pellet_sprites`, D-054 amended) for both themes; numeric `pellets` stays as fallback. Placeholder regenerated (one extra sheet row); original rebuilt from `~/Downloads/theme/sprites.png` (the path in the task, `pacman_sprites.png`, did not exist). Output pixel-identical to before.

## 2026-12-08 — T708 feedback 2 (review)
- Measured: original dot is 2x2 at tile offset (3,3) (same as ours, centred in the 16 px corridor); the energizer is an 8x8 block with rows 4,6,8,8,8,8,6,4 (ours was a smaller circle 2,6,6,8,8,6,6,2). New optional manifest key `pellets` (D-054), measured by the build script. The placeholder was already centred (test added).

## 2026-12-08 — T505 feedback (review)
- HUD and title scene draw no HIGH SCORE number while the high score is 0; the 1UP score still shows "00" (drawing path split in HudView._draw_scores).

## 2026-12-08 — T708 feedback (review)
- Optional manifest keys `points` (score popup rects) and `player.round` (D-053): `PointsPopup` draws sprites, font fallback; `PlayerView.update_ready` shows the full circle in READY. Placeholder sheet generates both; `original` takes them from the source sheet.

## 2026-12-08 — T708 (review)
- User saved the source sheet; `tools/make_original_theme.py` now builds maze walls (+24 px), sprites (source 16 px grid) and manifest. New optional manifest key `door_offset_y` (original: 2) fixes the door line. Stale theme/tool names fixed.

## 2026-12-08 — T707 feedback (review)
- Placeholder theme gets a generated `maze.png` (D-051, `render_wall_art`); local theme moved to `assets/themes/original/` (gitignored, not in wheel), `local_root` removed.

## 2026-12-08 — T707 (review)
- Local theme folder `local_themes/<name>` (gitignored, D-050) found first by `ThemeLoader`; optional `maze.png` = `Theme.maze_image` drawn by MazeView; missing theme falls back with a warning. Build: `uv run python -m tools.make_original_theme <source.png>` then `--theme original`.

## 2026-12-08 — T204 feedback 4 (review)
- Wall outline drawn `_WALL_INSET` (=1) px deeper into wall tiles: 10 px visible corridor, tile grid unchanged, dots/sprites stay centred. `_tile_outline` now computes line ends (convex/concave/straight). Screenshots T204_spacious_*.png, before/alt in T204_before_*, T204_inset2_*.

## 2026-12-08 — T204 feedback 3 (review)
- Wall lines now on the wall tile's edge pixel (8 free px per corridor, dot 3..4 centred, sprite centre 3.5 matches); right-angle turns lose their corner pixel (1 px bevel, `_round_corners`). Screenshots T204_rounded_*.png.

## 2026-12-08 — T204 feedback (review)
- Pellets/energizers centred on the visual 8x8 tile (not the actor centre offset 3,4); dot at +3,+3, energizer is a cached 8x8 circle. Test updated.
- 2nd feedback: measured pixels; wall lines sat on tile columns 0 and 8 (7 free px, odd), so a 2 px dot was always 0.5 px off. Walls now drawn on the open tile's own last row/column: 6 free px, dot centred exactly (2/2 gaps). Sprite centre (4.0) matches.

## 2026-12-08 — T704 feedback (review)
- User kept every (est.) value. D-049: siren limits and title prompt blink listed in a second MECHANICS 14 table (tested against their modules); last-pellet-ends-the-tick kept (no behaviour change, golden hash unchanged). CLAUDE.md edits (hard rule 4 cites D-003/D-004; Map lists FIDELITY_AUDIT.md) handed to the user.

## 2026-12-08 — T704 (review)
- `docs/memory/FIDELITY_AUDIT.md`: every MECHANICS section mapped to tests; 8 tests added (tunnel player speed, eyes ignore no-up, ghosts move during eating pause, bonus removed on death/level end, full 3.1/3.2/14 tables vs code). MECHANICS 14 flash constant renamed to the code's name (D-048). (est.) play-test review pending with the user. 699 tests pass.

## 2026-12-08 — T703 (review)
- `domain/replay.py` (recorder, replayer, SHA-256 state hash) and a golden 3000-tick level-1 hash test (seeded random-walk script: 2 deaths, 2 energizers, 1 bonus). 691 tests pass.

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

## Archive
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

# STATE — read first, every session (keep ≤ 60 lines)

## Now
- Phase: P7 — Polish
- Active task: none (T716 in review)
- Waiting for review: T505 feedback 3 (GAME  OVER two spaces, D-058 am. 1), T715 (replay recording, store, list and playback screens, D-063), T716 (theme creator from one zip, placeholder removed, D-064)

## Environment
- OS: Manjaro Linux (x86_64)
- Python: 3.13.7
- pygame-ce: 2.5.8

## Open questions for the user
- (T704: CLAUDE.md hard rule 4 should cite D-003/D-004 instead of D-015, and the Map should list FIDELITY_AUDIT.md; the user applies these edits.)
- (T716: CLAUDE.md Map should list `docs/theme_template/` and `tools/make_theme.py`; hard rule 4 could add "the repo ships no theme; arcade-derived files only in gitignored local themes (D-050, D-064)". T705: the wheel ships no theme, so installed users need a theme location outside the package.)

## Notes for the next session
- Views can iterate over PelletField for remaining (TilePos, PelletKind) pairs.
- T716 (D-064): no theme is tracked; build one with `uv run python -m tools.make_theme ZIP [--name N]` (template: `docs/theme_template/`, `--template DIR`). Tests use `tests/support/synthetic_theme.py` via `ThemeLoader.use_root` (conftest; fixture `themes_root`); `load_local_theme` reads a user theme if present. App: selected -> `original` -> first present, else `NoThemeError` (exit 1, `NO_THEME_MESSAGE`).
- Rendering helpers consume the loaded theme surfaces and manifest. BitmapFont.width returns native pixels.
- T204 adds cached normal and flashing maze surfaces and a live PelletView. Call MazeView.update once per simulation tick while flashing.
- T301 adds Actor and TickContext. Actor construction and reset take a PixelPos. Subclasses check passability before using the one-pixel movement helper.
- T302 adds Player. Pass input through Player.set_desired and start eating pauses after consuming pellets in the world tick.
- T303 adds World.step(Intent) (player move, pellets, score), core.intent.Intent, KeyboardController, PlayerView, PlayScene (default scene; test pattern via --test-pattern).
- T401 adds Ghost(Actor, ABC) and navigation.choose_direction/neighbor. Subclasses implement the `scatter_target` property and `chase_target(ctx)`; `speed_pct` returns normal ghost speed until T405 (D-031).
- T402 adds ChaserGhost, AmbusherGhost, FlankerGhost, ShyGhost and `factory.create_ghosts() -> dict[GhostId, Ghost]` (MECHANICS 1.2 starts, GhostId order). Ghosts carry no id; the dict key is the id (D-032).
- T403 adds `ModeController(level)`: `tick() -> ModeChanged | None`, `mode`, `pause()`/`resume()` for fright, `restart(level)` for new level and life lost (D-033).
- T404: World owns ModeController + ghosts; `ghosts`, `mode`, `ghost_targets()`; ModeChanged calls on_mode_change and is the tick's first event; one TickContext per ghost (D-034).
- T404 adds `GhostView(ghost_id, ghost, theme)` and `DebugOverlay(world, theme)` (F1 in PlayScene, `scene.debug_overlay`).
- T405 adds `ghosts/states.py` (D-035). `Ghost(start, facing, state=None)` delegates speed/step/plan/target to its state; `ghost.release()`, `ghost.on_mode_change()`, `ghost.is_waiting`, `ghost.state` (flags). Factory: chaser Roaming, others WaitingInHouse.
- T406 adds `GhostHouse(level)` (D-036): world step 4 calls `on_pellet_eaten()` on a pellet tick, else `tick()`, and releases the returned ids. `on_life_lost()`/`restart_level(level)` are not wired yet (no life-lost/level flow in World).
- T407 adds `FrightController` (`world.fright`; D-037), state hooks `on_energizer(frightens)`/`on_fright_end()`, `ghost.is_frightened`, `TickContext.rng`, `World(maze, level, rng=None)` (re-seeds on construction). `fright.reset(level)` and RNG re-seed after a life lost wait for P5 GameFlow.
- T408 adds `ghost.eat()` (frightened only, else ValueError) → Eyes → EnteringHouse → `revive()` → WaitingInHouse at `ghost.house_slot` (factory arg). World step 5 passes newly waiting ghosts to `house.admit` (chaser returned at once; D-038). GHOST_EATEN freeze done in T504. Views do not draw eyes yet (T506).
- T409 adds Elroy hooks on `Ghost` (`elroy_level(ctx)`, `suspend_elroy()`, `resume_elroy()`, `roaming_speed_pct(ctx)`), overridden by `ChaserGhost` (D-039). `world.restart_life()` suspends it, `world.start_level()` resumes it (T504).
- T501 adds `domain/collision.py` (`touches`, `CollisionResolver`; D-040): world step 6 emits `GhostEaten` (combo points already set, reset per energizer) and `PlayerDied`. GameFlow stops play on `world.is_player_caught` (T504).
- T501 feedback: `ghost.is_eyes` (Eyes, EnteringHouse) and GhostView draws `ghost.eyes.<dir>` (D-041); T506 keeps death/level-clear visuals.
- T502 adds `domain/scoring.py` `ScoreKeeper` (D-042): `award(events)` sums `event.awarded_points` (PelletEaten, GhostEaten, BonusEaten) and returns `ExtraLifeAwarded` once per game; `lives` (3, incl. the one in play), `lose_life()`, `new_game()` keeps `high_score`. `World(..., scores=None)` / `world.scores`; World awards at the end of each tick.
- T503 adds `domain/bonus.py` `BonusItem` (D-043), `world.bonus` (step 7: `tick(player_tile)`, then spawn check on pellet ticks) and `rendering/bonus_view.py` `BonusView` (drawn in PlayScene).
- T504 adds `GameFlow(maze, rng, scores)` (`tick(intent)`, `phase`, `world`, `is_over`, `new_game()`) and `domain/game_phases.py` (D-044). Views read `phase.player_visible`, `ghosts_visible`, `moves_actors`, `is_player_dying`, `is_maze_flashing`, `eaten_ghosts` (GhostEaten with points/position for T505), `kind` (GamePhaseKind: READY/GAME_OVER text for T505). PlayScene exposes `flow`; T506 draws the death animation and `MazeView.set_flashing` from these flags. T701 replaces PlayScene's auto `new_game()` after GAME_OVER with the title.
- T706 adds `Intent.invincible_toggle` (F2), `world.invincible` (settable; PlayScene toggles it, `GameFlow.new_game` clears it) and `CollisionResolver.resolve(..., invincible=)`; the debug overlay appends " INVINCIBLE" to the mode name.
- T505 adds `rendering/hud_view.py` `HudView(flow, theme, font)` (drawn last-but-debug in PlayScene): 1UP/HIGH SCORE, reserve lives (lives-1) and last 7 level icons bottom strip, READY!/GAME OVER row 20, ghost points during GHOST_EATEN. Death/level-clear visuals stay in T506. 1UP blinks via `draw(surface, tick)`, `ONE_UP_BLINK_TICKS` 16 (est.).
- T506: `PlayerView.update_death(dying)` each tick (PlayScene); PlayScene calls `maze_view.set_flashing(phase.is_maze_flashing)` and `update()` every tick. Death clip (40 ticks) holds its last frame for the rest of the 90-tick DYING animation.
- WAVs are flat in the theme folder (`<key>.wav`); loops are whole clips.
- T602 adds `audio/` `SoundManager(player, bus, flow, volume)` (D-045): `update()` once per tick after publishing events; `toggle_mute()`; `SoundPlayer` Protocol. PlayScene(theme, bus, player, volume) exposes `sounds`. T702 passes the saved volume; the mixer is initialised in `App(audio=True)` only.
- T701 adds `scenes/title_scene.py` `TitleScene(theme, scores, on_start)`; `Scene.escape_quits` (False in PlayScene: ESC calls `on_exit`); `PlayScene(..., *, scores, on_exit)` with P pause (`is_paused`, `SoundManager.silence_loop`). App owns the shared `ScoreKeeper` and switches Title/Play; `PROMPT_BLINK_TICKS` 30 (est.).
- T702 adds `config/settings.py` (`Settings`, `load_settings`, `save_settings`; `~/.pacman-replica/settings.json`), `KeyboardController(bindings)`, `PlayScene(key_bindings=)`, `App(settings=, settings_path=, fullscreen=)`; F11 toggles and saves fullscreen; CLI flags (`--scale/--theme/--fullscreen/--no-fullscreen`) override for one run and are not saved. tests/conftest.py redirects the default settings path.
- T703/T715: `domain/replay.py` `InputRecorder`/`Recording` (`to_json`/`from_json`, `has_player_input`)/`InputReplayer` (`new_game`, `step`, `replay(maze, scores)`)/`world_state_hash`; golden hash in tests/domain/test_replay.py (ARCHITECTURE 7). T715 (D-063): `PlayScene(seed=, on_game_end=)`, App saves via `data/replay_store.py` `ReplayStore` (`REPLAY_DIR`, cap 50); `ReplayListScene`, `ReplayScene`; `rendering/game_views.py` `GameViews` shared by play/replay.
- T704 adds `docs/memory/FIDELITY_AUDIT.md` (section -> tests map, (est.) review table, deviations). Tests now parse MECHANICS 3.1, 3.2 and 14 tables and compare them with levels.py/constants.py; MECHANICS 14's second table (presentation-only est. values) is checked against sound_manager/title_scene (D-049).
- T707 (D-050, D-051): `Theme.maze_image` (optional `maze.png`) is the wall art; the synthetic test theme ships a generated one (`render_wall_art`). Local themes are gitignored (D-052, D-064: door offset via manifest `door_offset_y`). Tests that need generated walls pass `maze_image=None`.
- T708 feedback (D-053): optional manifest keys `points` (popup rects, `rendering/points_popup.py` `PointsPopup`, font fallback) and `player.round`; `PlayerView.update_ready(ready)` is called by PlayScene each tick.
- T708 feedback 2 (D-054): optional manifest key `pellets` (`PelletStyle`: `dot_size`, `dot_offset`, `energizer_rows`); `PelletView` reads it, defaults equal the synthetic test theme. Feedback 3: optional manifest key `pellet_sprites` (`dot`/`energizer`: `rect` on the sheet + tile `offset`); `PelletView` prefers it over `pellets`. `make_theme` `build.maze.pellet_color` cuts them onto a new 16 px sheet row. Blink rate stays the code constant.
- T708 feedback 5 (D-055): `build.sprites.blank_unused` blanks every sheet pixel outside manifest rects; positions unchanged.
- T709 (D-056): optional `font.blocks` (colour to glyph row; exact colour draws that block untinted). `make_theme` measures them with `build.font.block_rows`.
- T710 (D-057): optional `attract` manifest section (`AttractManifest`); `TitleScene.stage`; the title draws a static `2UP` (col 22; not the HUD). Strings live only in the theme manifest.
- T710 feedback (D-057 amended): the scene lays out `NAME---"NICKNAME"` (closing quote under the header's last M, col 22); manifest names are plain; `"` is a required font charset character. Feedback 4 (am. 4): leading `-` on names; language 0 dashes to the M, other languages spaces with the nickname's first letter under the header's N; legend unshifted and centred (cols 10/12/15).
- T710 feedback 6 (D-057 amendment 6): title labels/scores on the HUD rows 0-1 (shared public constants in hud_view); no 2UP in play; Enter works at any moment again (D-059 am. 3).
- T711 (D-059, feedback 2): `AttractChase(theme, font)` (`update()`, `draw(surface)`, `finished`, `reset()`) on row 20 between the ghost list and the legend. TitleScene runs `TitleStage`s: names L1, legend, chase, names L2 (legend hidden), legend, chase, PROMPT; Enter at any stage (feedback 4); feedback 3: second-language rows switch one by one (`ATTRACT_REPLACE_STEP_TICKS` 90), header row 5, ghost rows 7/10/13/16 (D-057 am. 10) (`scene.stage`; `prompt_tick`/`legend_tick` are gone). (est.) constants in FIDELITY_AUDIT.
- T712 (D-060): the user's sounds feed the local original theme (now via `make_theme` `build.sounds`, ffmpeg). Missing: `energizer`. Unused files: 01 credit, 04 corner munch, 16 coffee break.
- T713 (D-061): `MenuScene(theme, buttons)` + `Button(label, on_press)` is the new start scene; Start -> TitleScene(on_back -> menu) -> PlayScene(on_exit -> title). `Scene.escape_quits` is gone; only Leave game / window close quit (`App._quit_requested`). Settings/Replay open `ComingSoonScene` via `App.set_screen_factory(MenuScreen.SETTINGS|REPLAY, factory(theme) -> Scene)`: T714/T715 register theirs (Escape callback: `app.show_menu(theme)`, public since T714). App converts mouse event `pos` to logical pixels.
- T714 (D-062): `SettingsScene` is the Settings screen; `Settings.starting_lives` -> `ScoreKeeper(starting_lives=)` / `scores.new_game(lives)` / `GameFlow(starting_lives=)`; `Recording.starting_lives` (default 3) for T715; `App.apply_settings`, `App.settings`; `ThemeLoader.available()`.

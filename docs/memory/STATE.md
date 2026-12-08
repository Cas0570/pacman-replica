# STATE — read first, every session (keep ≤ 60 lines)

## Now
- Phase: P4 — Ghosts
- Active task: none
- Next task: run `tools/doc.py next` (T405 ghost state machine; needs T404)
- Waiting for review: T404

## Environment
- OS: Manjaro Linux (x86_64)
- Python: 3.13.7
- pygame-ce: 2.5.8

## Open questions for the user
- none

## Notes for the next session
- Views can iterate over PelletField for remaining (TilePos, PelletKind) pairs.
- The packaged placeholder theme is available. Frightened and flashing clips use the shared manifest keys.
- Rendering helpers consume the loaded theme surfaces and manifest. BitmapFont.width returns native pixels.
- T204 adds cached normal and flashing maze surfaces and a live PelletView. Call MazeView.update once per simulation tick while flashing.
- T301 adds Actor and TickContext. Actor construction and reset take a PixelPos. Subclasses check passability before using the one-pixel movement helper.
- T302 adds Player. Pass input through Player.set_desired and start eating pauses after consuming pellets in the world tick.
- T303 adds World.step(Intent) (player move, pellets, score), core.intent.Intent, KeyboardController, PlayerView, PlayScene (default scene; test pattern via --test-pattern).
- T401 adds Ghost(Actor, ABC) and navigation.choose_direction/neighbor. Subclasses implement the `scatter_target` property and `chase_target(ctx)`; `speed_pct` returns normal ghost speed until T405 (D-031).
- T402 adds ChaserGhost, AmbusherGhost, FlankerGhost, ShyGhost and `factory.create_ghosts() -> dict[GhostId, Ghost]` (MECHANICS 1.2 starts, GhostId order). Ghosts carry no id; the dict key is the id (D-032).
- T403 adds `ModeController(level)`: `tick() -> ModeChanged | None`, `mode`, `pause()`/`resume()` for fright, `restart(level)` for new level and life lost (D-033).
- T404: World owns ModeController + ghosts (all reset to HOUSE_EXIT facing LEFT, temporary until T405/T406); `ghosts`, `mode`, `ghost_targets()`; ModeChanged requests reversals and is the tick's first event; one TickContext per ghost (D-034). TickContext still has fright_active=False.
- T404 adds `GhostView(ghost_id, ghost, theme)` and `DebugOverlay(world, theme)` (F1 in PlayScene, `scene.debug_overlay`).

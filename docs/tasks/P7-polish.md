# P7 — Polish and release

### T701 — Title scene and pause
**Needs:** T504 · **Spec:** ARCHITECTURE 4.5 · MECHANICS 13

**Files:** `scenes/title_scene.py`, `PlayScene` pause.

**Done when:**
- [x] Title shows the game name, high score and `PRESS ENTER`; Enter starts a game; after GAME_OVER the game returns to the title keeping the high score.
- [x] `P` pauses and resumes (everything frozen, `PAUSED` shown); ESC in play returns to the title.
- [x] Tests for the scene transitions.

### T702 — Settings and window options
**Needs:** T701 · **Spec:** ARCHITECTURE 5 · CONVENTIONS 2.5

**Files:** `config/settings.py`, app wiring.

**Done when:**
- [x] `Settings` dataclass: scale, fullscreen, volume, theme, key bindings; saved as JSON in `~/.pacman-replica/settings.json`.
- [x] Missing or invalid file → defaults plus a logged warning, never a crash.
- [x] F11 toggles fullscreen; CLI flags override saved settings for that run.
- [x] Tests use `tmp_path`.

### T703 — Determinism and replay test
**Needs:** T504 · **Spec:** ARCHITECTURE 7 · MECHANICS 8.2

**Done when:**
- [ ] `InputRecorder` / `InputReplayer` (intents per tick).
- [ ] Replaying a recording gives an identical world-state hash.
- [ ] A golden test: a scripted 3000-tick run of level 1 matches a stored hash; docs say how to update it on purpose.

### T704 — Fidelity audit
**Needs:** T506, T602, T703 · **Spec:** MECHANICS 12, 14

**Done when:**
- [ ] `docs/memory/FIDELITY_AUDIT.md` maps every MECHANICS section to the tests that cover it; missing tests added.
- [ ] Every (est.) value reviewed with the user after play-testing; changes logged in DECISIONS.
- [ ] Remaining deviations listed with reasons.

### T705 — Performance, packaging and README
**Needs:** T704, T702 · **Spec:** CONVENTIONS 1

**Done when:**
- [ ] Steady 60 FPS at scale 4 on the user's machine (profile with `cProfile` if not).
- [ ] `uv build` produces a wheel that includes maze data and themes; installed game runs.
- [ ] README: controls, run instructions, theme guide; version 1.0.0.

### T706 — Invincibility debug key
**Needs:** T504 · **Spec:** MECHANICS 10 · ARCHITECTURE 4.4, 4.5

**Files:** `core/intent.py`, `controls/keyboard.py`, `domain/world.py` (`invincible` flag), `domain/collision.py`, `scenes/play_scene.py`, `rendering/debug_overlay.py`.

**Done when:**
- [x] F2 toggles invincibility through a new `Intent` flag; the domain stays free of pygame.
- [x] While on, a lethal ghost touch does nothing (no `PlayerDied`); frightened ghosts can still be eaten.
- [x] The debug overlay shows an "INVINCIBLE" label next to the mode name while it is on.
- [x] Off by default; resets to off on a new game. Tests: keyboard mapping, collision with the flag on and off.

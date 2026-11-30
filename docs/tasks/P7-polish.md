# P7 — Polish and release

### T701 — Title scene and pause
**Needs:** T504 · **Spec:** ARCHITECTURE 4.5 · MECHANICS 13

**Files:** `scenes/title_scene.py`, `PlayScene` pause.

**Done when:**
- [ ] Title shows the game name, high score and `PRESS ENTER`; Enter starts a game; after GAME_OVER the game returns to the title keeping the high score.
- [ ] `P` pauses and resumes (everything frozen, `PAUSED` shown); ESC in play returns to the title.
- [ ] Tests for the scene transitions.

### T702 — Settings and window options
**Needs:** T701 · **Spec:** ARCHITECTURE 5 · CONVENTIONS 2.5

**Files:** `config/settings.py`, app wiring.

**Done when:**
- [ ] `Settings` dataclass: scale, fullscreen, volume, theme, key bindings; saved as JSON in `~/.pacman-replica/settings.json`.
- [ ] Missing or invalid file → defaults plus a logged warning, never a crash.
- [ ] F11 toggles fullscreen; CLI flags override saved settings for that run.
- [ ] Tests use `tmp_path`.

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

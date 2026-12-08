# P6 — Audio

### T601 — Placeholder sounds
**Needs:** T202 · **Spec:** ASSETS 1, 2, 3

**Files:** `tools/make_placeholder_sounds.py` (stdlib `wave`, `math`, `array` only), WAVs in the placeholder theme.

**Done when:**
- [x] Every sound key of ASSETS 3 gets an original synthesized sound (simple square/sine tones and sweeps); loops contain whole wave cycles so they loop without clicks.
- [x] 16-bit mono 22 050 Hz; one-shots ≤ 2 s, `game_start` ≤ 4 s.
- [x] Deterministic output; a test checks the WAV format of every theme sound.

### T602 — Sound manager
**Needs:** T601, T504 · **Spec:** ARCHITECTURE 4.5, 6 · CONVENTIONS 2.1

**Files:** `audio/sound_manager.py`, a `SoundPlayer` Protocol, wiring in `PlayScene`.

**Done when:**
- [ ] Subscribes to domain events: munch alternates `munch_a`/`munch_b`; one-shots for energizer, ghost eaten, bonus, extra life, death, game start.
- [ ] Background loop priority: eyes loop > fright loop > siren; siren level 1–5 chosen by pellets remaining (thresholds as (est.) constants).
- [ ] `M` toggles mute; master volume from settings; silently does nothing without an audio device.
- [ ] Tests use a fake `SoundPlayer` and assert which sounds play for event sequences.

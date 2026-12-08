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
- [x] `InputRecorder` / `InputReplayer` (intents per tick).
- [x] Replaying a recording gives an identical world-state hash.
- [x] A golden test: a scripted 3000-tick run of level 1 matches a stored hash; docs say how to update it on purpose.

### T704 — Fidelity audit
**Needs:** T506, T602, T703 · **Spec:** MECHANICS 12, 14

**Done when:**
- [x] `docs/memory/FIDELITY_AUDIT.md` maps every MECHANICS section to the tests that cover it; missing tests added.
- [x] Every (est.) value reviewed with the user after play-testing; changes logged in DECISIONS.
- [x] Remaining deviations listed with reasons.

### T706 — Invincibility debug key
**Needs:** T504 · **Spec:** MECHANICS 10 · ARCHITECTURE 4.4, 4.5

**Files:** `core/intent.py`, `controls/keyboard.py`, `domain/world.py` (`invincible` flag), `domain/collision.py`, `scenes/play_scene.py`, `rendering/debug_overlay.py`.

**Done when:**
- [x] F2 toggles invincibility through a new `Intent` flag; the domain stays free of pygame.
- [x] While on, a lethal ghost touch does nothing (no `PlayerDied`); frightened ghosts can still be eaten.
- [x] The debug overlay shows an "INVINCIBLE" label next to the mode name while it is on.
- [x] Off by default; resets to off on a new game. Tests: keyboard mapping, collision with the flag on and off.

### T707 — Local maze-art theme (gitignored)
**Needs:** T204 · **Spec:** ASSETS 1, 2 · ARCHITECTURE 5 · CONVENTIONS 1

**Files:** theme loading (search a local theme folder), `.gitignore`, `pyproject.toml` / build config, a local theme folder (gitignored), tests.

**User decision:** the user explicitly allows a 1:1 recreation of the maze wall artwork from their own reference screenshot (`~/Downloads/Pac-Man_gameplay_(1x_pixel-perfect_recreation).png`) as a **local, gitignored** theme only. This is a scoped exception to hard rule 4 / ASSETS 1 (maze wall artwork only; no sprites, sounds, fonts or logos). Record it in DECISIONS.

**Done when:**
- [x] DECISIONS entry records the exception and its limits: local theme only, gitignored, never committed, never packaged, never in screenshots under `docs/`.
- [x] A local theme folder (e.g. `src/pacman/assets/themes/original/`, in `.gitignore`) is found by the theme loader and selectable with `--theme NAME` and in settings; a missing local theme falls back to the default with a logged warning.
- [x] The local theme's maze image reproduces the reference screenshot's wall artwork on our maze layout (same tile grid; compare against the reference), including the pellet and energizer positions as they look in the reference.
- [x] Nothing derived from the reference image is tracked by git, included in the wheel (`uv build`) or needed by the tests; the packaged placeholder theme and its rendering are unchanged and the full test suite passes without the local theme.
- [x] Screenshots of the result stay outside `docs/` (not committed).

### T708 — Original theme: house door line and 1:1 sprites
**Needs:** T707 · **Spec:** ASSETS 1, 2, 3 · ARCHITECTURE 5

**Files:** the local `original` theme (gitignored), its build script in `tools/` (no image data), theme manifest handling if needed, tests.

**User decision:** the user explicitly wants the local `original` theme to use the arcade artwork from https://www.spriters-resource.com/arcade/pacman/asset/52631/ : the ghost-house door line drawn correctly, and the sprites exactly 1:1 with that source. This extends D-050 (maze walls only) to the sprites of that one source, for the local, gitignored theme only. Amend D-050 (or add a decision) with the extension and its limits.

**Done when:**
- [x] DECISIONS records the extension. Limits stay: only the gitignored `original` theme folder holds the art; nothing derived from the source is tracked by git, put in the wheel, shown in `docs/` or needed by tests; sounds, fonts and logos stay out of scope; the build script holds no image data and reads the source from a path argument.
- [x] The source image is obtained for the user's local use. If it cannot be downloaded automatically (site blocks automated access, needs a browser), stop and ask the user to save it locally and give the path; do not work around access controls.
- [x] The house door line in the `original` maze art is correct (position, length, colour, 1 px weight as in the source) and still works with the door handling in `MazeView`.
- [x] The `original` theme's sprite sheet and manifest use the source sprites 1:1 (player, ghosts and their frightened/flashing/eyes looks, bonus items, death animation), cut on the exact source pixel grid with matching frame order and sizes, so anchors and the animation keys in the manifest keep working.
- [x] The packaged placeholder theme and its tests are unchanged and the full suite passes without the local theme.
- [x] Screenshots of the result stay outside `docs/`.
- [x] Feedback: score popups (200..1600, 100..5000) come from theme sprites (`points` manifest key) with the font as fallback; READY draws the full-circle player frame (`player.round`); both themes (D-053).
- [x] Feedback 2: pellets 1:1 in the `original` theme (manifest key `pellets`, D-054); placeholder verified centred by test.

### T709 — Original theme: arcade font and zip-based build
**Needs:** T708 · **Spec:** ASSETS 1, 2, 3 · ARCHITECTURE 5

**Files:** `tools/make_original_theme.py` (no image data), the local `original` theme (gitignored), font/theme manifest handling, `BitmapFont` loading if needed, tests.

**User decision:** the user wants the local `original` theme to use the arcade's font sheet (`~/Downloads/theme/font.png`: letters, digits and punctuation in the colours the arcade uses, in several colour rows) for all on-screen text, and wants the theme built from a single zip file that contains `sprites.png` and `font.png` (the sprite sheet also holds the maze). This extends D-050/D-052 (walls and sprites) to the font of that one source, for the local, gitignored theme only. Amend those decisions. The "namco" word in the font sheet is a logo and stays out of scope: do not copy it into the theme (blank it).

**Done when:**
- [x] DECISIONS records the extension and its limits: only the gitignored `original` theme folder holds the art; nothing derived from the source is tracked, packaged, shown in `docs/` or needed by tests; sounds and logos stay out of scope; the tool holds no image data.
- [x] `uv run python -m tools.make_original_theme PATH.zip` builds the whole `original` theme from a zip holding `sprites.png` and `font.png` (also accept a folder with the same two files); a missing or malformed zip, or a missing member, gives a clear error and leaves any existing theme untouched. Tests build a synthetic zip and read no real source art.
- [x] The `original` theme's `font.png` and font manifest map every glyph the game draws (letters, digits, the punctuation it uses) and the arcade colour rows to the theme's text colours (white text, the accent colour used for READY!, the 1UP/HIGH SCORE colours and so on), cut on the exact source grid, without the logo; unused glyphs may be blanked like unused sprites.
- [x] `BitmapFont`/`HudView`/`TitleScene`/`PointsPopup` fallback text and every other text draw use the theme font; the placeholder theme keeps its own generated font and is unchanged; text that the original font has no glyph for degrades gracefully (no crash, a logged warning once).
- [x] The full suite passes without the local theme; screenshots of the title, READY!, GAME OVER, PAUSED and the HUD stay outside `docs/` for the original theme.

### T710 — Start screen: character introduction and 2UP
**Needs:** T709, T701 · **Spec:** ASSETS 1, 3 · MECHANICS 13 · ARCHITECTURE 4.5

**Files:** `scenes/title_scene.py` (or a new attract scene it hands over to), `rendering/hud_view.py`, theme manifest (an optional `attract` section with the names), tests.

**User decision:** the user wants the arcade's iconic start screen: a "CHARACTER / NICKNAME" introduction where each ghost's sprite appears with its name and nickname in its own colour, first in the original (Japanese, romanised) language and afterwards in English, plus a `2UP` label next to `1UP` and the high score. Hard rule 4 / D-004 still say tracked files use behaviour names, so **the names and nicknames live in the theme manifest, not in tracked code or tests**: the packaged `placeholder` theme supplies behaviour-based names (chaser, ambusher, flanker, shy) in both language lines, and the gitignored `original` theme supplies the arcade names. Record this in DECISIONS (it extends D-050/D-052/D-056 to those strings for the local theme).

**Done when:**
- [x] Optional theme manifest section `attract` (header text, and per ghost: sprite animation key, colour, original-language name and nickname, English name and nickname); the scene reads only this, so no character names appear in tracked source or tests; a theme without the section keeps the current plain title.
- [x] The title/attract scene shows the header, then each ghost in order (chaser, ambusher, flanker, shy): its sprite appears, then its name and nickname in its own colour, first in the original language and after that in English (document the exact sequence and timing as named presentation constants; if the arcade order is known and differs from this reading, say so), then (T711 feedback: since then the order is names in the first language, pellet legend, chase, names in English with the legend hidden, legend again, chase again, `PRESS ENTER`; `TitleStage`) the `PRESS ENTER` prompt; Enter starts the game at any moment, also before the prompt (T711 feedback 4, D-059 am. 3; a theme without `attract` shows the prompt at once).
- [x] A `2UP` label is drawn next to `1UP` and `HIGH SCORE` in the header on the title/start screen only (never in the in-game HUD), static, with no score value (single player); the title draws the labels and scores on the same top rows as the HUD (`hud_view` row constants); 1UP is static on the title and blinks only in the in-game HUD (feedback 8); the hidden zero high score keeps working.
- [x] The `original` theme's manifest gets the arcade names and nicknames and ghost colours from the arcade font colour blocks, built by `tools/make_original_theme.py` (strings only, no image data in tracked files); the placeholder gets its behaviour names.
- [x] Tests with synthetic theme data (sequence timing, Enter accepted at every stage, 2UP absent from the HUD, theme without `attract`, 2UP drawn); the suite passes without the local theme; screenshots of several moments of the sequence for both themes (original ones outside `docs/`).

### T711 — Start screen: energizer chase animation
**Needs:** T710 · **Spec:** MECHANICS 8.4 · ASSETS 3 · ARCHITECTURE 4.5

**Files:** `scenes/title_scene.py` (or a small `rendering/attract_chase.py` the scene owns), tests.

**User decision:** the start screen shows the arcade's attract chase: an energizer sits on the screen; the four ghosts chase the player across the screen; the player eats the energizer, turns round and chases the now frightened ghosts, eating them one after another with the ghost points (200, 400, 800, 1600) shown; then the sequence restarts. **Feedback 2:** the chase sits between the ghost list and the pellet legend (row 20) and plays once after the first-language names and the legend, and once more after the English names; PRESS ENTER follows the second chase (no loop afterwards). **Feedback 3:** the English names replace the first language one ghost row at a time (90 ticks apart); the header sits on row 5 and the ghost rows on 7/10/13/16.

**Done when:**
- [x] A presentation-only animation (no domain `World`; deterministic, advanced by the scene tick) with named presentation constants for rows, speeds and timings (all (est.): the spec has no numbers for it; list them in the FIDELITY_AUDIT table like the T710 timings, not in MECHANICS 14).
- [x] Sequence: energizer (blinking, from the theme's `pellet_sprites`) at a fixed spot; the player runs towards it with the four ghosts (chaser, ambusher, flanker, shy order) behind him, using the theme's move animations; he eats the energizer, the ghosts turn frightened (`ghost.frightened`, flashing near the end if it looks right) and he turns round and eats them one by one with the theme's points sprites (200/400/800/1600 from the scoring constants, not hard-coded); eaten ghosts vanish (or become eyes if that is simple); the run finishes once the player has left the screen (`AttractChase.finished`, `reset()` rewinds it; the scene plays it twice).
- [x] It runs on the start screen (twice, see feedback 2; no loop) on row 20, between the last ghost row and the pellet legend, on rows that do not overlap the intro, legend or PRESS ENTER prompt; nothing already on the screen moves (if no clean rows exist, stop and report the options). It keeps running until the game starts. Enter starts the game at any moment (T711 feedback 4). A theme without `attract` shows no animation.
- [x] Works with both themes using only theme sprites (no new art), reuses the existing animation/popup helpers where they fit.
- [x] Tests with synthetic theme data (positions at chosen ticks, the energizer is eaten when the player reaches it, ghost points order and values, finish and reset, order of the title stages, Enter at every stage, no animation without `attract`); suite passes without the local theme; screenshots of several moments for both themes (original ones outside `docs/`).

### T712 — Original theme: use the user's arcade sounds
**Needs:** T711 · **Spec:** ASSETS 2 · ASSETS 3

**Files:** `tools/make_original_theme.py` (or a sibling tool), the local gitignored `src/pacman/assets/themes/original/`, tests, docs.

**User decision:** the user supplied their own arcade sound files (16 mp3s in `~/Downloads/sounds`; the user wrote `~/Documents/sounds`, which does not exist) and wants them used in the local `original` theme where they fit, plus a list of the sounds that are missing. Same limits as the art exception (D-050): the sound files live only in the gitignored `original/` folder; nothing derived is committed, packaged, put under `docs/` or needed by tests; tracked tool scripts hold no audio data.

**Done when:**
- [x] Map each file to the theme's sound keys (see `_SOUNDS` in `resources/manifest.py` and the placeholder manifest): credit, start music -> `game_start`, eating dots (+ corner variant -> `munch_a`/`munch_b` as fits), extend -> `extra_life`, ghost normal move and spurt moves #1-#4 -> `siren_1`..`siren_5`, fruit -> `bonus_eaten`, turn to blue -> `fright_loop` (and/or `energizer`), eating ghost -> `ghost_eaten`, return to home -> `eyes_loop`, fail -> `death`, coffee break music (unused: no intermission in scope). State the mapping and any judgement call.
- [x] Convert to the format the loader reads (check pygame-ce mp3 support and `ffmpeg`; if conversion needs a tool that is not installed, stop and report), trim silence only if needed; loops must loop cleanly (siren, fright, eyes); keep levels comparable to the placeholder sounds.
- [x] Only sounds that fit replace the placeholder ones in `original/`; the manifest `sounds` keys and every other key stay valid; the theme still loads and the game plays with it.
- [x] A list of missing sounds (theme keys with no matching user file, and user files with no key) in the summary and in `docs/memory/STATE.md`/DECISIONS; no sound is invented or synthesized to fill gaps (keep the existing placeholder one and say so).
- [x] Doc entry (DECISIONS) records the widened exception: sounds from the user's own files, local only. The build is repeatable (tool takes the source folder as an argument); the gate passes with and without the local theme.

### T713 — Main menu and Escape flow
**Needs:** T712 · **Spec:** ARCHITECTURE 4.5 · ARCHITECTURE 5

**Files:** `scenes/menu_scene.py` (new), `app.py`, `scenes/title_scene.py` / `scenes/play_scene.py` (Escape handling), tests.

**User decision:** when the game starts a new pre-start screen shows the text "PAC MAN" and "made by Cas Doorn" (own wording, theme font, no logo art) with four buttons: Start, Settings, Replay, Leave game. Keyboard (up/down + Enter) and mouse both work; the selected button is highlighted in the theme's accent colour. Start goes to the existing title screen and from there to the game as built so far. Settings and Replay open the screens of T714 and T715; until those exist their buttons open a placeholder "coming soon" state or are disabled (say which). Leave game quits.

**Escape flow:** in a game Escape returns to the existing title screen (the pre-menu start screen); Escape on the title screen returns to the new main menu; Escape on the main menu does nothing. Only the Leave game button (or closing the window) ends the program, so `escape_quits` is gone or false everywhere. Escape from Settings or Replay returns to the main menu.

**Done when:**
- [x] `MenuScene` with a small `Button` value/helper (presentation only; texts and layout as named constants; layout in tiles of the 224 x 288 logical screen so it scales with the window).
- [x] The scene factory in `App` starts on the menu (the `--screenshot`/`--ticks` options and the test-pattern/preview scenes keep working; the default start scene is the menu).
- [x] Escape flow as described, with tests for every transition (game -> title -> menu -> nothing; Leave quits; window close quits) and for button selection by key and mouse.
- [x] Works with both themes using only theme font/colours (no new art); screenshots of the menu in both themes (original ones outside `docs/`).
- [x] Docs: STATE, SESSION_LOG, DECISIONS entry for the flow, FIDELITY_AUDIT untouched (no gameplay change).

### T714 — Settings screen and starting lives
**Needs:** T713 · **Spec:** ARCHITECTURE 4.5 · ASSETS 3

**Files:** `scenes/settings_scene.py` (new), `config/settings.py`, `domain/scoring.py` / `domain/game_flow.py` (starting lives injection), `app.py`, tests.

**User decision:** the Settings button opens a screen with a volume slider in the game's own style (drawn with theme font and pellet-like marks, no new art), a "lives" setting from 1 to 5, and every setting that exists: window scale, fullscreen, theme, key bindings (rebind per action) and mute if it is a setting. Settings are saved with the existing settings file; Escape returns to the menu.

**Done when:**
- [x] `Settings` gains `starting_lives` (1 to 5, default `STARTING_LIVES`; invalid values fall back with a logged warning like the other fields); `ScoreKeeper`/game flow take the starting lives as a constructor argument. The default stays 3 and every existing test and replay hash is unchanged. `config/constants.py` is not edited (hard rule 10).
- [x] Controls: slider (keys left/right and mouse drag), number selector 1 to 5, toggles and choosers for scale/fullscreen/theme, key rebinding flow (press new key; reject duplicates; Escape cancels), a Reset to defaults entry. Changes apply at once where possible (volume, fullscreen, scale, theme) and the next game uses the lives value.
- [x] Rendering in logical pixels with theme font; works with both themes.
- [x] Tests: settings round trip, invalid lives fall back, lives reach `ScoreKeeper` and the HUD shows the chosen count, slider maths, duplicate-key rejection; suite passes without the local theme.
- [x] A recording must store the starting lives so T715 can replay it (add to `Recording` with a default of 3 for old data; domain stays free of pygame).

### T715 — Replay recording, saving and playback screen
**Needs:** T714 · **Spec:** ARCHITECTURE 4.5 · ARCHITECTURE 7

**Files:** `scenes/replay_list_scene.py`, `scenes/replay_scene.py` (new), `domain/replay.py`, `app.py`/`PlayScene` wiring, a small replay store in `data/` (outside the domain), tests.

**User decision:** the replay system (InputRecorder, Recording, InputReplayer, state hash) exists but is not connected. Connect it: every game records its inputs and, when the game ends or the player leaves it, the recording is saved as a file (JSON with seed, starting lives, theme-independent inputs, final score and the state hash) under the user data folder. The Replay button opens a list of saved replays (date, score, level); choosing one plays it back deterministically with the normal rendering and sound, and Escape stops it and returns to the list.

**Done when:**
- [x] Recording is made in `PlayScene` through the existing recorder (no domain change besides serialisation); saved on game over or when leaving via Escape; an unsaved empty game is not stored.
- [x] Store: save, list, load, delete-oldest cap (named constant), tolerant of corrupt files (logged, skipped), path from the existing data-dir helper; fully testable with a tmp dir.
- [x] `ReplayListScene` (keyboard and mouse, scrolling when long, empty state text) and `ReplayScene` (plays a `Recording` via `InputReplayer` ticks; verifies the final hash and shows "replay finished"; speed unchanged).
- [x] A replay uses the starting lives stored in the recording, not the current setting.
- [x] Tests: round trip, same hash after load and replay, corrupt file skipped, cap, list ordering; suite passes without the local theme.

### T716 — Theme creator from one zip; remove the placeholder theme
**Needs:** T715 · **Spec:** ASSETS 2 · ASSETS 3 · ASSETS 5

*Later (T718): the template now lives in `theme_template/` at the repo root and `--template` is gone.*

**Files:** `tools/make_theme.py` (new, replaces the two original-theme tools), `docs/theme_template/` (new template), `resources/` (missing-theme handling), tests (synthetic themes), `docs/spec/ASSETS.md`, docs.

**User decision:** "I do want an easy way to upload one zip with all the audio files, font png and sprites/maze png to be able to create a new theme. It should ask for a theme name and then create it accordingly. Create a template file for users to easily fill in. Remove the placeholder theme and the creator of it and also delete the create original theme." The default theme stays `original` (the user confirmed; `DEFAULT_THEME_NAME` is not changed).

**Reading of the request (main session; tell the user if you read it differently):**
- "Create original theme" means the builder tools `tools/make_original_theme.py` and `tools/make_original_sounds.py`, whose logic moves into the one generic tool. The user's local gitignored `src/pacman/assets/themes/original/` folder is NOT deleted or rebuilt by you.
- "The placeholder theme and its creator" means `src/pacman/assets/themes/placeholder/`, `tools/make_placeholder_theme.py` and `tools/make_placeholder_sounds.py` (and their tests).

**Done when:**
- [x] `uv run python -m tools.make_theme ZIP [--name NAME]` unpacks one zip (audio files, `font.png`, `sprites.png`, `maze.png` and an optional filled-in `manifest.json`/template file), asks interactively for the theme name when `--name` is not given (validate: letters, digits, `-`/`_`, not existing unless `--force`), and creates `src/pacman/assets/themes/<name>/` accordingly. The generic tool reproduces what `make_original_theme.py` and `make_original_sounds.py` did (sprite cell layout, font blocks, maze wall shift, door offset, pellet sprites, attract strings including the language names, mp3 or wav audio converted to the theme's wav format with trimming and level matching, as far as they were generic), driven by the manifest/template values in the zip, so no arcade names or art layout constants are hard-coded in tracked code (this also closes the open concern about arcade names in a tracked tool). Missing optional files fall back to documented defaults; missing required ones give a clear error listing what is missing.
- [x] A template for users: `docs/theme_template/` with a commented guide (`README.md`) and a fill-in `manifest.template.json` listing every key, each sound/animation/sprite name, cell sizes and rects with example values and short descriptions, plus the expected zip layout. No arcade art or audio in it (own minimal content only). A helper `uv run python -m tools.make_theme --template [DIR]` writes the template files out. A test checks the template validates against the manifest schema.
- [x] Themes created from a zip stay local: the new theme folders under `assets/themes/` remain gitignored except for nothing (the committed repo then ships no theme at all; update `.gitignore` accordingly, keep the `original` entry's intent) — state what you did, and check the wheel question for T705 in the notes.
- [x] Delete the placeholder theme folder, `tools/make_placeholder_theme.py`, `tools/make_placeholder_sounds.py`, `tools/make_original_theme.py`, `tools/make_original_sounds.py` and their tests; fix every reference (rg for `placeholder` in src, tests, tools, docs, CLAUDE.md is the main session's: list what needs changing there instead of editing it).
- [x] Tests that used the placeholder as their theme now use a synthetic theme built in code under `tests/` (a small helper builds a valid theme folder in a tmp dir with generated own art/sounds; no files from the user's themes). The suite and the quality gate must pass with and without the local `original` folder; theme-dependent pixel tests may skip only when no theme can be built (they should not).
- [x] Running the app when the default theme is missing (fresh clone) shows a clear message scene or exit message: "No theme found: create one with `uv run python -m tools.make_theme your.zip`" (keep `DEFAULT_THEME_NAME` = `original`, do not add a fallback theme name). The Settings screen lists whatever themes exist.
- [x] Verification: build a theme named `t716-check` from the user's source files (zip at `/tmp/claude-1000/s/678947119742/scratchpad/theme.zip` if it exists, else make one from `/home/casdoorn/Downloads/theme/sprites.png` and `font.png`, plus the mp3s in `/home/casdoorn/Downloads/sounds`) through the new tool in a temp copy of the themes dir or with the folder removed afterwards, compare its files with the existing `original` folder (same sprites, maze, font, sounds within the converter's determinism), and show screenshots of the title, game, GAME OVER and settings with it; delete `t716-check` afterwards.
- [x] Docs: ASSETS.md (new sections replace the placeholder brief 4 and rewrite 5), DECISIONS entry (supersedes the placeholder-theme decisions; D-050 limits stay: arcade-derived files only in gitignored local themes), STATE, SESSION_LOG, FIDELITY_AUDIT if it references the placeholder, `tests/test_docs.py` stays green.

### T717 — Persistent high score that cannot be edited by hand
**Needs:** T716 · **Spec:** ARCHITECTURE 2 · ARCHITECTURE 8

**Files:** `data/high_score_store.py` (new), `config/settings.py` (path), `app.py`, tests, docs.

**User decision:** "Safe the highscore somewhere aswell. Make it so that it can't be changed by hand so don't store it in plain numbers." Today the high score lives only in the running session (`ScoreKeeper.high_score`, started at 0 in `App`). Save it between sessions in the user data folder, and make hand-editing useless: the file must not contain the number in plain digits and must carry an integrity check, so an edited or truncated file is detected.

**Honest limit (state it in D-0xx and the summary):** the game is open source and runs on the player's machine, so no local scheme is unbreakable; the goal is that the number cannot be read or changed with a text editor, and any edit makes the file invalid. Do not claim more.

**Done when:**
- [x] `HighScoreStore` in `data/` (no pygame, no domain changes): `load() -> int` and `save(score: int)`, file `high_score.dat` next to the settings in the data dir (`config/settings.py` gets the path constant, tests use a tmp dir via `conftest`, like the replay folder).
- [x] Format: not plain text digits. Encode the score together with a random per-file salt/nonce, obfuscate it (e.g. XOR with a keystream derived from the salt and a build-time constant) and append an HMAC-SHA256 (stdlib `hmac`/`hashlib`/`secrets`) over salt + payload keyed by a constant in the source plus the player's data-dir identity if that is cheap and stable (do not use anything that changes when the folder moves unless you say so). Version byte up front so the format can change. Constants named, no new dependencies (a new dependency needs a DECISIONS entry; prefer stdlib).
- [x] Load rules: a missing file is 0; a file with a wrong version, wrong length or failing MAC is rejected, logged once as a warning, and treated as 0 (never crash, never trust a partial value); the bad file is renamed aside (`.bad`) so it is not overwritten silently, keeping only the latest one.
- [x] Wiring in `App`: the stored value seeds `ScoreKeeper(high_score=...)` at start (the title shows it again, and the title still hides a 0). Save only when the high score actually increased: at game over and when leaving a game with Escape (like replays). Writes are atomic (write temp then rename) and failures are logged, never raised. Replays must not read or write the stored high score (a replay uses its recorded `start_high_score`).
- [x] Settings or replay files edited by hand must not be able to change the stored high score (they don't touch it); say so.
- [x] Tests: round trip, no plain digits in the file bytes for several scores (the decimal string of the score is not a substring, and two saves of the same score differ because of the salt), changing any single byte is detected, truncated and empty file, wrong version, `.bad` handling, atomic write leaves no temp file, App seeds the keeper and saves only on increase, replay does not touch it, title shows the stored score.
- [x] Docs: DECISIONS entry (format, limit, rule), ARCHITECTURE section 2/3 `data` line if needed, STATE, SESSION_LOG; no MECHANICS change.

### T705 — Performance, packaging and README
**Needs:** T704, T702 · **Spec:** CONVENTIONS 1

**Done when:**
- [ ] Steady 60 FPS at scale 4 on the user's machine (profile with `cProfile` if not).
- [ ] `uv build` produces a wheel that includes maze data and themes; installed game runs.
- [ ] README: controls, run instructions, theme guide; version 1.0.0.

### T718 — Move the theme template to the repo root; drop --template
**Needs:** T717 · **Spec:** ASSETS 5

**Files:** `docs/theme_template/` -> `theme_template/` (repo root), `tools/make_theme.py`, `tests/resources/test_make_theme.py`, docs.

**User decision:** "Yes move it to the root folder and remove the --template flag from make_theme since its not really needed."

**Done when:**
- [x] The template folder (`README.md`, `manifest.template.json`) lives at `theme_template/` in the repo root (move the files with the normal file tools; no git commands that change the tree). `docs/theme_template/` no longer exists.
- [x] `tools/make_theme.py`: `TEMPLATE_DIR` points at `ROOT / "theme_template"` (no leading slash in the second operand), the `--template` option, `TEMPLATE_FILES` and the copy-out code are removed, the usage text and help no longer mention it. The tool still reads the template's `manifest.template.json` as the default layout when the zip has no manifest.
- [x] The template README no longer tells people to run `--template`; it says to copy or read the folder.
- [x] Tests: the `--template` test is removed; the "template validates against the schema" and "zip without a manifest uses the template" tests keep passing against the new path; add a test that `TEMPLATE_DIR` exists and holds both files.
- [x] Every reference is updated to the new path or wording: `docs/spec/ASSETS.md`, `docs/memory/DECISIONS.md` (add a short note to D-064, do not rewrite its history), `STATE.md`, the T716 text in `docs/tasks/P7-polish.md` (keep it as history but add a pointer line), packaging notes if any (`rg theme_template`). `CLAUDE.md` is NOT edited (the user said no `CLAUDE.md` edits for now).
- [x] Note in DECISIONS that the root `theme_template/` folder is outside the package, so it is not shipped in the wheel.

### T719 — Save the high score when the window is closed
**Needs:** T718 · **Spec:** ARCHITECTURE 5

**Files:** `app.py`, tests.

**User decision:** "Yes we should save it on closing the window too." (T717 saves only at game over and on Escape.)

**Done when:**
- [x] Closing the window (quit event) during a game saves the high score when it beat the stored one, through the same `_leave_game` / store path as Escape; closing from the title, menu, settings or replay screens writes nothing unless the in-memory score is above the stored one (e.g. after a game was left earlier).
- [x] The Leave game button on the menu saves in the same way. A failed write is logged, never raised, and never blocks the exit.
- [x] A replay running when the window closes does not touch the stored score.
- [x] Tests: window close mid-game saves a higher score; does not write when not beaten; Leave game after a game saves; close during a replay writes nothing.
- [x] STATE, SESSION_LOG, a line in D-065.

# P2 — Themes and rendering foundation

### T201 — Theme manifest and loader
**Needs:** T006 · **Spec:** ASSETS 1, 2, 3

**Files:** `resources/manifest.py` (pure dataclasses + validation), `resources/theme.py` (`ThemeLoader` → `Theme`), `tests/resources/` with a tiny fixture theme.

**Done when:**
- [x] `ThemeManifest.from_dict(data, base_path)` validates everything in ASSETS 3 and raises one `ThemeError` that lists **all** problems (missing keys, missing files, frames outside the sheet, missing font characters).
- [x] `ThemeLoader.load(name)` resolves `pacman/assets/themes/<name>/` via `importlib.resources` and returns a `Theme` with surfaces, animations data, colours, font and sound paths. Sounds load only if the mixer is initialised.
- [x] `--theme NAME` CLI option (default `placeholder`).
- [x] A test loads every folder under `assets/themes/` that has a manifest.

### T202 — Placeholder theme: sprites and font
**Needs:** T201 · **Spec:** ASSETS 1, 3.1, 4

**Files:** `tools/make_placeholder_theme.py`; output in `src/pacman/assets/themes/placeholder/`.

**Done when:**
- [ ] The script draws every required animation with pygame (headless) following the ASSETS 4 brief and writes `sprites.png`, `font.png`, `manifest.json`, plus 0.1 s silent WAV stubs for every sound key (replaced in T601).
- [ ] Running it twice produces byte-identical files.
- [ ] `--preview out.png` writes a ×4 contact sheet of all animations; attach it to the review summary.
- [ ] Nothing resembles the arcade characters (ASSETS 1).

### T203 — Sprite sheet, animation and bitmap text
**Needs:** T201 · **Spec:** ASSETS 3, 3.2

**Files:** `rendering/sprite_sheet.py`, `rendering/animation.py`, `rendering/text.py`, tests.

**Done when:**
- [ ] `SpriteSheet.frame(col, row)` returns cached subsurfaces.
- [ ] `Animation`: built from manifest data; `tick()`, `reset()`, `current_frame`, `is_finished` (non-looping).
- [ ] `BitmapFont.draw(surface, text, col, row, color)` draws on the tile grid, recolouring glyphs.
- [ ] Headless tests for frame stepping and text width.

### T204 — Maze view
**Needs:** T102, T202, T203 · **Spec:** ASSETS 3.2 · MECHANICS 1.1

**Files:** `rendering/maze_view.py` (`MazeView`, `PelletView`), a temporary maze preview scene.

**Done when:**
- [ ] Walls are drawn procedurally from the maze data as outlines along wall/corridor edges in the theme wall colour, the door as a bar; the static maze is rendered once to a cached surface.
- [ ] Dots and blinking energizers drawn from `PelletField` (`ENERGIZER_BLINK_TICKS`).
- [ ] `MazeView.set_flashing(bool)` alternates the wall colour for LEVEL_CLEAR.
- [ ] `--screenshot` of the preview attached to the review summary.

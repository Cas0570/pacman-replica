# Theme template

A theme is the game's look and sound: sprites, font, optional maze artwork and
15 sounds. Gameplay never changes with the theme. Themes are local: the
repository ships none, and `src/pacman/assets/themes/*/` is gitignored, so
artwork you have no rights to share never leaves your machine.

## Quick start

1. `uv run python -m tools.make_theme --template my-theme` writes this README and
   `manifest.template.json` into `my-theme/`.
2. Draw `sprites.png` and `font.png` in the layout below (or describe your own
   layout in the manifest), add your sound files and, if you like, `maze.png`.
3. Optional: fill in `manifest.template.json` and save it as `manifest.json`.
4. Zip the files (sub-folders are fine) and run
   `uv run python -m tools.make_theme my-theme.zip` — it asks for a theme name
   (letters, digits, `-`, `_`), or pass `--name NAME`; `--force` replaces an
   existing theme of that name.
5. Play: `uv run pacman --theme NAME`, or pick it in Settings.

## Zip layout

```
my-theme.zip
├── sprites.png        required: the sprite sheet (16 x 16 px cells)
├── font.png           required: the bitmap font (8 x 8 px glyphs)
├── maze.png           optional: wall artwork (transparent elsewhere)
├── manifest.json      optional: filled-in manifest.template.json
└── sounds/            optional: one file per sound key (.wav, .mp3, .ogg, .flac)
```

Only file names count, not folders. A missing required file stops the build
with a list of everything missing; nothing is changed then. Without
`manifest.json` the template's own values below are used. Without `maze.png`
the game draws its own wall outlines. A sound key without a file becomes a
short silence (the tool lists those keys). Anything other than 16-bit WAV at
the output rate needs `ffmpeg` on the PATH.

## Default sprite layout (`sprites.png`, 192 x 160 px)

Cells are `[column, row]`, 16 x 16 px each. Actors are drawn centred on their
tile; leave a transparent background.

| Row | Columns | Content |
|---|---|---|
| 0 | 0-2, 3-5, 6-8, 9-11 | player moving up, left, down, right (3 frames each) |
| 1 | 0 | player "round" frame shown while a round starts |
| 1 | 1-11 | player death animation (11 frames, plays once) |
| 2-5 | 0-1, 2-3, 4-5, 6-7 | ghosts `chaser`, `ambusher`, `flanker`, `shy` moving up, left, down, right (2 frames each) |
| 6 | 0-1, 2-3 | frightened ghost, flashing (fright ending) ghost |
| 6 | 4-7 | eyes only, looking up, left, down, right |
| 7 | 0-7 | bonus items `cherry`, `strawberry`, `peach`, `apple`, `grapes`, `starship`, `bell`, `key` |
| 8 (y 128-135) | 24 px each | score pop-ups 200, 400, 800, 1600, 100, 300, 500, 700 |
| 8 (y 136-143) | 24 px each | score pop-ups 1000, 2000, 3000, 5000 |
| 9 (y 144-151) | 8 px each | dot (x 0) and energizer (x 8), drawn where they sit in an 8 x 8 tile |

## Default font (`font.png`, 128 x 24 px)

8 x 8 glyphs, 16 per row, in this order:
`ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!-./:" ` (the last one is a space).
Draw them white on transparent: the game tints them per text colour. A font
with one pre-coloured copy of the charset per colour can use `font.blocks`
(or let the tool measure them with `build.font.block_rows`).

## Manifest keys

| Key | Required | Meaning |
|---|---|---|
| `name` | no | display name (default: the theme name) |
| `version` | yes | always `1` |
| `sprite_sheet.frame_size` | yes | `[16, 16]` |
| `animations` | yes | every clip below: `frames` (cells), `ticks_per_frame` (60 ticks = 1 s), `loop` |
| `font.glyph_size`, `font.charset` | yes | `[8, 8]`; the charset must hold at least the default characters |
| `font.blocks` | no | `{"#RRGGBB": first glyph row}` for pre-coloured copies |
| `colors` | yes | `background`, `wall`, `door`, `pellet`, `text`, `text_accent`, `wall_flash`; optional `text_red` (GAME OVER) |
| `points` | no | score pop-up rects `[x, y, w, h]`; missing values are written with the font |
| `pellet_sprites` | no | `dot` / `energizer`: `rect` (up to 8 x 8) and `offset` inside the tile |
| `pellets` | no | drawn dots instead: `dot_size`, `dot_offset`, `energizer_rows` |
| `door_offset_y` | no | moves the ghost-house door bar down 0-6 px to match `maze.png` |
| `attract` | no | title introduction: `header` (needs an `M`) and per ghost `animation`, `color`, `lines` of `[name, nickname]` per language |
| `sounds` | no | written by the tool (`<key>.wav`) |
| `build` | no | how the tool cuts your files (next section); not copied into the theme |

Animation keys: `player.move.<dir>`, `player.round` (optional),
`player.death`, `ghost.<id>.move.<dir>` for ids `chaser`, `ambusher`,
`flanker`, `shy`, `ghost.frightened`, `ghost.flashing`, `ghost.eyes.<dir>`,
`bonus.<kind>`; `<dir>` is `up`, `left`, `down`, `right`.

Sound keys: `munch_a`, `munch_b` (alternate per dot), `energizer`,
`fright_loop`, `eyes_loop`, `siren_1` ... `siren_5` (rising with fewer dots),
`ghost_eaten`, `bonus_eaten`, `extra_life`, `death`, `game_start`.

Colour values in `colors` and `attract` may be `@font.block.N`: the colour of
the N-th font block (counted from 0).

## `build` options (all optional)

| Key | Default | Meaning |
|---|---|---|
| `sprites.region` | whole picture | `[x, y, w, h]` of `sprites.png` that becomes the sheet |
| `sprites.transparent` | none | `#RRGGBB` made transparent |
| `sprites.blank_unused` | `false` | clear every sheet pixel no clip, pop-up or pellet uses |
| `maze.source` | `maze.png` if present | picture holding the maze (may be `sprites.png`) |
| `maze.region` | whole picture | `[x, y, w, h]` of the maze in that picture |
| `maze.top` | 24 (0 for a 288 px tall region) | screen y where the region goes (screen is 224 x 288) |
| `maze.wall_color` | none | keep only pixels of this colour as walls |
| `maze.min_component` | 0 | drop groups of touching wall pixels smaller than this |
| `maze.transparent` | none | without `wall_color`: colour made transparent |
| `maze.door_color` | none | measure `door_offset_y` from this colour |
| `maze.pellet_color` | none | cut the smallest group of this colour (dot) and the largest (energizer) to a new 16 px row under the sheet and write `pellet_sprites` |
| `font.transparent` | none | colour made transparent |
| `font.keep` | every cell | only these characters' cells are copied |
| `font.block_rows` | none | the charset repeats every N glyph rows in another colour; each block's main colour becomes a `font.blocks` entry |
| `audio.sample_rate` | 44100 | WAV output rate |
| `audio.peak` | 12000 | every sound is scaled to this peak (of 32767) |
| `sounds.<key>` | `"<key>.*"` | file name pattern (`*`, `?`), or `{"file": ..., "blip": N, "trim": true, "normalize": true}`; `blip` picks the N-th audible part (parts are split by 10 ms of silence), `trim` drops leading and trailing silence |

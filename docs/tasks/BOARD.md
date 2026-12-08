# Task board

Status values: `todo` · `in-progress` · `review` (done by Claude, waiting for the user) · `done` · `blocked`.
Workflow rules: CLAUDE.md. Full task text: `uv run python tools/doc.py task T###`.
Next ready task: `uv run python tools/doc.py next`.

## P0 — Foundation — `P0-foundation.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T001 | Bootstrap and verify the toolchain | done | — |
| T002 | Directions and positions | done | T001 |
| T003 | Timers, RNG and the fixed-step clock | done | T001 |
| T004 | Event bus, domain enums and domain events | done | T002 |
| T005 | Constants and the level table | done | T003, T004 |
| T006 | App shell and main loop | done | T003 |

## P1 — Maze and pellets (domain) — `P1-maze.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T101 | Maze model | done | T002, T005 |
| T102 | Pellet field | done | T101 |

## P2 — Themes and rendering foundation — `P2-assets.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T201 | Theme manifest and loader | done | T006 |
| T202 | Placeholder theme: sprites and font | done | T201 |
| T203 | Sprite sheet, animation and bitmap text | done | T201 |
| T204 | Maze view | done | T102, T202, T203 |

## P3 — Player — `P3-player.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T301 | Actor base class and tick context | done | T101, T005 |
| T302 | Player movement | done | T301 |
| T303 | Player in a playable world | done | T302, T102, T203, T204 |

## P4 — Ghosts — `P4-ghosts.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T401 | Ghost base class and navigation | done | T301, T004 |
| T402 | The four personalities | done | T401 |
| T403 | Scatter/chase mode controller | done | T005 |
| T404 | Ghosts in the world, ghost views and debug overlay | done | T402, T403, T303 |
| T405 | Ghost state machine | done | T404 |
| T406 | Ghost-house release rules | done | T405 |
| T407 | Frightened mode | done | T405 |
| T408 | Eaten ghosts: eyes and revival | done | T407, T406 |
| T409 | Elroy | done | T406 |

## P5 — Rules and game flow — `P5-rules.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T501 | Collisions | done | T408 |
| T502 | Scoring, lives and extra life | done | T501 |
| T503 | Bonus item | done | T502 |
| T504 | Game flow phases | done | T503, T409 |
| T505 | HUD and on-screen text | done | T504 |
| T506 | Death, level-clear and fright visuals | done | T505, T407 |

## P6 — Audio — `P6-audio.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T601 | Placeholder sounds | done | T202 |
| T602 | Sound manager | done | T601, T504 |

## P7 — Polish and release — `P7-polish.md`

| ID | Task | Status | Needs |
|---|---|---|---|
| T701 | Title scene and pause | done | T504 |
| T702 | Settings and window options | done | T701 |
| T703 | Determinism and replay test | done | T504 |
| T704 | Fidelity audit | done | T506, T602, T703 |
| T706 | Invincibility debug key | done | T504 |
| T707 | Local maze-art theme (gitignored) | done | T204 |
| T708 | Original theme: house door line and 1:1 sprites | done | T707 |
| T709 | Original theme: arcade font and zip-based build | done | T708 |
| T710 | Start screen: character introduction and 2UP | done | T709, T701 |
| T711 | Start screen: energizer chase animation | done | T710 |
| T712 | Original theme: use the user's arcade sounds | done | T711 |
| T713 | Main menu and Escape flow | done | T712 |
| T714 | Settings screen and starting lives | done | T713 |
| T715 | Replay recording, saving and playback screen | done | T714 |
| T716 | Theme creator from one zip; remove the placeholder theme | done | T715 |
| T717 | Persistent high score that cannot be edited by hand | done | T716 |
| T718 | Move the theme template to the repo root; drop --template | review | T717 |
| T719 | Save the high score when the window is closed | review | T718 |
| T705 | Performance, packaging and README | todo | T704, T702 |

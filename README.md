# pacman-replica

A 1:1 gameplay replica of the 1980 arcade maze game in Python (pygame-ce):
same maze, same movement and cornering, the same four ghost behaviours,
scatter/chase timers, frightened mode, speed tables, bonus items and scoring.
The documented arcade bugs are fixed. All art and sound is original and lives
in swappable themes.

> Status: scaffold only. The task plan in `docs/tasks/BOARD.md` builds the game step by step.

## Quick start

```bash
# once: install uv (https://docs.astral.sh/uv/)
git init && git add -A && git commit -m "chore: project scaffold"
uv sync                              # creates .venv with Python 3.13 and all dependencies
uv run python tools/check.py         # format, lint, types, tests (all must pass)
uv run pacman                        # works from task T006 onwards
```

## Working with Codex

Open the repo root in Codex (model **GPT-6.1 Sol**) and start a **new chat for
every task**. Codex reads `AGENTS.md` automatically; everything it needs to
remember lives in `docs/memory/`.

| You type | Codex does |
|---|---|
| `next` | approves tasks in review, picks the next ready task, builds it, hands it back for review |
| `do T302` | works on that specific task |
| `T302 feedback: the player stops one pixel early` | reopens T302 and fixes only that |
| `status` | summarises where the project stands, changes nothing |

After each task: read the review summary, run the "Try it" command, look at
the diff, and commit with the suggested message. Then open a new chat and
type `next`.

Tip: use a higher reasoning level for the tricky tasks (T302 cornering,
P4 ghosts, T504 game flow) and a lower one for small ones.

## Repository map

```
AGENTS.md            instructions Codex reads first
docs/memory/         STATE (now), DECISIONS (why), LESSONS (pitfalls), SESSION_LOG (history)
docs/tasks/          BOARD.md + one file per phase (P0–P7)
docs/spec/           MECHANICS, ARCHITECTURE, ASSETS, CONVENTIONS
src/pacman/          the game (core, config, domain, controls, resources, rendering, audio, scenes)
tests/               mirrors src/pacman; also architecture and docs consistency tests
tools/               check.py (quality gate), doc.py (targeted doc reader), asset generators
```

## Controls (planned)

Arrows or WASD to move · P pause · M mute · F1 debug overlay · F11 fullscreen · Esc back/quit

## Credits

Gameplay rules follow *The Pac-Man Dossier* by Jamey Pittman
(pacman.holenet.info). This is a non-commercial learning project. It contains
no original arcade graphics, sounds or code; the arcade game and its
characters are trademarks of their owner.

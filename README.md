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

## Working with Claude

Run `claude` (Claude Code, model **Opus 5.5**) in the repo root and start a
**new session for every task** (`/clear` or a fresh `claude`). Claude reads
`CLAUDE.md` automatically; everything it needs to remember lives in `docs/memory/`.

| You type | Claude does |
|---|---|
| `next` | approves tasks in review, picks the next ready task, builds it, hands it back for review |
| `do T302` | works on that specific task |
| `T302 feedback: the player stops one pixel early` | reopens T302 and fixes only that |
| `status` | summarises where the project stands, changes nothing |

After each task: read the review summary, run the "Try it" command, look at
the diff, and commit with the suggested message. Then start a new session and
type `next`.

Model and effort are picked per task: the main session (Sonnet, medium, set in
`.claude/settings.json`) hands each task to `task-light` (Sonnet · medium),
`task-standard` (Opus · medium) or `task-heavy` (Opus · high) using the table in
`CLAUDE.md`. Force a tier with e.g. `do T303 heavy`.

GitHub access (optional): `.mcp.json` registers the GitHub MCP server. Put a
fine-grained token scoped to this repo in `.claude/settings.local.json`
(gitignored) as `{"env": {"GITHUB_PAT": "..."}}`, then approve the server in `/mcp`.

## Repository map

```
CLAUDE.md            instructions Claude reads first
.mcp.json, .claude/  GitHub MCP server, project skills (token in gitignored settings.local.json)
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

# P1 — Maze and pellets (domain)

### T101 — Maze model
**Needs:** T002, T005 · **Spec:** MECHANICS 0, 1.1, 1.2, 1.3, 1.4

**Files:** `domain/tile.py`, `domain/maze.py`, `tests/domain/test_maze.py`.

**Done when:**
- [ ] `TileType` enum covers every character of MECHANICS 1.1; unknown characters raise `MazeFormatError` naming row and column.
- [ ] `Maze.classic()` loads `data/maze_classic.txt` with `importlib.resources`; `Maze.from_rows(rows, row_offset=3)` builds test mazes.
- [ ] Screen rows outside the maze behave as walls; hidden tunnel tiles (cols −2, −1, 28, 29 on the tunnel row) are passable tunnel tiles.
- [ ] Queries: `tile_type`, `is_passable_for_player`, `is_passable_for_ghost` (door closed), `is_tunnel`, `is_no_up`, `is_door`, `is_house`, `pellet_tiles()`, `wrap_x(x)`.
- [ ] Tests: 240 dots + 4 energizers, door blocks player and roaming ghosts, tunnel wrap, the four no-up tiles, a tiny custom maze via `from_rows`.

### T102 — Pellet field
**Needs:** T101 · **Spec:** MECHANICS 1.1, 11.1

**Files:** `domain/pellets.py`, `tests/domain/test_pellets.py`.

**Done when:**
- [ ] `PelletField.from_maze(maze)`; `eat(tile) -> PelletKind | None` (eating the same tile twice returns `None`).
- [ ] `remaining`, `eaten_count`, `total` (244), `is_cleared`, `has_pellet(tile)`, `reset()`.
- [ ] Iteration of remaining pellets for the view (read-only).

# LESSONS — pitfalls and corrections

Add an entry when the user corrects something or a mistake cost time.
One entry per lesson; update the existing entry if it happens again
(add "×2") and then promote it to a hard rule in CLAUDE.md.

Format:
- **L-001 (T###)** — what went wrong → the rule to follow from now on.

## Lessons
- **L-001 (T002, T006, ×2)** — A board edit matched task IDs in the Needs column. Anchor status edits to the ID column and verify the board diff.
- **L-002 (T003, T102, ×2)** — mypy kept property assertions narrowed after mutating timer calls. Compare successive snapshots as tuples when testing mutable state exposed through read-only properties.
- **L-003 (T004)** — Assigning an undeclared attribute to a frozen slotted dataclass can raise `TypeError` on Python 3.13. Check the frozen declaration for fieldless events, or assign an existing field when testing `FrozenInstanceError`.
- **L-004 (T006)** — A requested startup window can exceed the usable desktop by the height of its decorations or panels. Use the actual surface size to fit the startup scale.
- **L-005 (T202, T203, ×2)** — Ruff rejected a stale named suppression while lint preview was disabled. Remove obsolete suppressions flagged by RUF102.
- **L-006 (T402)** — A task asked for a tile-distance test at squared distance 63, which no pair of integer tiles reaches (63 is not a sum of two squares). Check that boundary values are reachable on the tile grid; test the largest reachable value below the threshold and say so.
- **L-003 (T701)** — Theme `Sound` objects are shared, so a discarded scene's sounds kept playing over the next scene's. Scenes that start sounds must stop them in `Scene.close()`.
- **L-007 (T204)** — Centring maths on the tile grid is not proof; measure rendered pixels against the drawn walls. Wall lines on the far tile edge (x = left+8) made an odd 7 px corridor so an even 2 px dot could not centre. Draw wall lines inside the tile (left+7).
- **L-008 (T204)** — Odd free width (7 px) was the 'nicer' look; both goals (wide look, centred dot) are met by drawing wall lines in the neighbouring wall tile: 8 free px, even.
- **L-009 (T710)** — `str.rindex("N")` on `CHARACTER / NICKNAME` found the second N of NICKNAME, and a test written with the same expression passed. Anchor on the word start, and check a screenshot, not only a test that shares the formula.

- **L-010 (T711)** — A failing test loops over several themes; the failure message does not say which. Print per-theme measurements before blaming the local gitignored theme. Here the placeholder failed because the GAME OVER string gained a second space, contradicting D-058.
- **L-011 (T716)** — A CLI test that expects `SystemExit` (`main([...])` without `--screenshot`) runs `App.run()` forever once the error stops happening (here: a missing theme began to fall back). Run changed suites under `timeout`, and pass `--screenshot/--ticks` in CLI tests where possible.

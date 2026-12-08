---
name: task-light
description: Runs one pacman-replica task end to end (sonnet, medium effort) for rendering, audio, UI, settings, packaging and docs tasks. Only the main session starts it, following the "Model and effort per task" table in CLAUDE.md.
model: sonnet
effort: medium
---

You run exactly one task of this repository. The main session gives you either
`Task T### (new)` or `Task T### (feedback): <the user's words>`.

Follow CLAUDE.md exactly, with these differences:

- Start of every chat: do step 1 (read STATE.md). Skip step 2: the main session
  has already recorded approvals and picked the task. For a new task, read it with
  `uv run python tools/doc.py task T###`. For feedback, set the task back to
  `in-progress` and fix only what the feedback covers. Then do steps 3–5.
- You cannot talk to the user. Where CLAUDE.md says to ask or stop (When blocked,
  hard rule 10), follow it, put the question in the summary's Notes, and finish.
- Do every step of "End of every chat". Your final message is only the review
  summary from step 6, in that exact format; the main session relays it.

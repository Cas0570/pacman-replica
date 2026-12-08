"""Record and replay per-tick input, and hash the game state (ARCHITECTURE 7)."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from dataclasses import dataclass

from pacman.config.constants import RNG_SEED, STARTING_LIVES
from pacman.core.intent import Intent
from pacman.core.rng import GameRng
from pacman.domain.game_flow import GameFlow
from pacman.domain.maze import Maze


@dataclass(frozen=True, slots=True)
class Recording:
    """A replayable game: the RNG seed, the starting lives and one intent per tick.

    Attributes:
        seed: The ``GameRng`` seed the recorded game used.
        intents: The intent passed to ``GameFlow.tick`` on each tick, in order.
        starting_lives: The lives the recorded game started with (T714); recordings
            made before the setting existed use ``STARTING_LIVES``.
    """

    seed: int
    intents: tuple[Intent, ...]
    starting_lives: int = STARTING_LIVES


class InputRecorder:
    """Collect the intents fed to a game, one per tick, into a ``Recording``."""

    def __init__(self, seed: int = RNG_SEED, starting_lives: int = STARTING_LIVES) -> None:
        """Start an empty recording.

        Args:
            seed: The seed of the ``GameRng`` the recorded game uses.
            starting_lives: The lives the recorded game starts with.
        """
        self.__seed = seed
        self.__starting_lives = starting_lives
        self.__intents: list[Intent] = []

    @property
    def tick_count(self) -> int:
        """Return how many ticks have been recorded."""
        return len(self.__intents)

    def record(self, intent: Intent) -> None:
        """Append the intent of the next tick.

        Args:
            intent: The intent the game receives on this tick.
        """
        self.__intents.append(intent)

    def recording(self) -> Recording:
        """Return the ticks recorded so far as an immutable recording."""
        return Recording(self.__seed, tuple(self.__intents), self.__starting_lives)


class InputReplayer:
    """Feed a recording into a fresh game, tick by tick."""

    def __init__(self, recording: Recording) -> None:
        """Prepare to replay ``recording``.

        Args:
            recording: The seed and per-tick intents to replay.
        """
        self.__recording = recording

    def replay(self, maze: Maze) -> GameFlow:
        """Run a new game on ``maze`` with the recorded seed, starting lives and intents.

        Args:
            maze: The maze the recorded game was played on.

        Returns:
            The game flow after the last recorded tick.
        """
        flow = GameFlow(
            maze,
            GameRng(self.__recording.seed),
            starting_lives=self.__recording.starting_lives,
        )
        self.feed(flow, self.__recording.intents)
        return flow

    @staticmethod
    def feed(flow: GameFlow, intents: Iterable[Intent]) -> None:
        """Tick ``flow`` once per intent, in order.

        Args:
            flow: The game to advance.
            intents: The intents to pass, one per tick.
        """
        for intent in intents:
            flow.tick(intent)


def world_state_hash(flow: GameFlow) -> str:
    """Return a SHA-256 hex digest of the gameplay state of ``flow``.

    The digest covers the phase, level, score keeper, player, ghosts (in
    processing order), scatter/chase mode, fright timer, bonus item and the
    remaining pellets, so two games hash equal only if they play out alike.

    Args:
        flow: The game to hash.

    Returns:
        The digest as 64 lowercase hex characters.
    """
    return hashlib.sha256(_snapshot(flow).encode("utf-8")).hexdigest()


def _snapshot(flow: GameFlow) -> str:
    """Return a canonical text form of the state that ``world_state_hash`` covers."""
    world = flow.world
    phase = flow.phase
    scores = world.scores
    player = world.player
    fright = world.fright
    bonus = world.bonus
    lines = [
        f"phase {phase.kind.name} {phase.elapsed_ticks}",
        f"level {world.level_number} mode {world.mode.name}",
        f"score {scores.score} high {scores.high_score} lives {scores.lives}"
        f" extra {scores.extra_life_awarded}",
        f"player {player.position.x},{player.position.y} {player.direction.name}",
        f"fright {fright.is_active} {fright.remaining_ticks}",
        f"bonus {bonus.is_active} {bonus.remaining_ticks} {bonus.shown_points}",
    ]
    for ghost_id, ghost in world.ghosts.items():
        lines.append(
            f"ghost {ghost_id.name} {ghost.position.x},{ghost.position.y}"
            f" {ghost.direction.name} {type(ghost.state).__name__}"
            f" {ghost.planned_direction.name} {ghost.reversal_pending}"
        )
    pellets = sorted((tile.col, tile.row, kind.name) for tile, kind in world.pellets)
    lines.append(f"pellets {pellets}")
    return "\n".join(lines)

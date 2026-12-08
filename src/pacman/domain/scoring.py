"""Score, lives, the one-time extra life and the session high score (MECHANICS 11)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pacman.config.constants import EXTRA_LIFE_SCORE, STARTING_LIVES
from pacman.domain.events import DomainEvent, ExtraLifeAwarded

if TYPE_CHECKING:
    from collections.abc import Iterable


class ScoreKeeper:
    """Keep one game's score and lives, and the high score across games of a session.

    Points come from the events that award them (``event.awarded_points``): dots,
    energizers, ghosts (the combo is set by the collision resolver, MECHANICS
    8.4) and bonus items (MECHANICS 11.1).
    """

    def __init__(self, high_score: int = 0) -> None:
        """Start a new game.

        Args:
            high_score: The session's high score so far.
        """
        self.__high_score = high_score
        self.__score = 0
        self.__lives = STARTING_LIVES
        self.__extra_life_awarded = False

    @property
    def score(self) -> int:
        """Return the current game's score."""
        return self.__score

    @property
    def high_score(self) -> int:
        """Return the highest score of the session, including the current game."""
        return self.__high_score

    @property
    def lives(self) -> int:
        """Return the lives left, counting the one in play (MECHANICS 11.2)."""
        return self.__lives

    @property
    def extra_life_awarded(self) -> bool:
        """Return whether this game's extra life was already awarded."""
        return self.__extra_life_awarded

    def award(self, events: Iterable[DomainEvent]) -> list[DomainEvent]:
        """Add the points of the given events to the score.

        Args:
            events: The tick's events; events without points add nothing.

        Returns:
            An ``ExtraLifeAwarded`` the first time this game's score reaches
            10,000 (MECHANICS 11.2), else nothing.
        """
        self.__score += sum(event.awarded_points for event in events)
        self.__high_score = max(self.__high_score, self.__score)
        if self.__extra_life_awarded or self.__score < EXTRA_LIFE_SCORE:
            return []
        self.__extra_life_awarded = True
        self.__lives += 1
        return [ExtraLifeAwarded(lives=self.__lives)]

    def lose_life(self) -> int:
        """Take one life and return the lives left; 0 means the game is over.

        Raises:
            ValueError: If no lives are left.
        """
        if self.__lives == 0:
            msg = "no lives left to lose"
            raise ValueError(msg)
        self.__lives -= 1
        return self.__lives

    def new_game(self) -> None:
        """Reset score, lives and the extra life; keep the session high score."""
        self.__score = 0
        self.__lives = STARTING_LIVES
        self.__extra_life_awarded = False

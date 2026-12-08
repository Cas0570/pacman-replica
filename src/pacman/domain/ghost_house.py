"""Ghost-house release rules: personal and global pellet counters and the idle timer.

MECHANICS 9.3 (personal counters), 9.4 (global counter after a life is lost),
9.5 (idle timer) and 12 (the global counter always switches off at 32).
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from pacman.domain.enums import GhostId
from pacman.domain.levels import (
    GLOBAL_COUNTER_OFF_AT,
    GLOBAL_RELEASE_AT,
    RELEASE_ORDER,
    house_dot_limit,
    house_idle_limit_ticks,
)


class GhostHouse:
    """Decide when the ghosts waiting in the house are released.

    The house tracks which of the ambusher, flanker and shy ghost still wait
    and returns, from each call, the ghosts the world must release, in release
    order. The chaser never waits at level start (MECHANICS 9.3).

    Per PLAYING tick the world calls ``on_pellet_eaten()`` when the player ate
    a pellet that tick and ``tick()`` otherwise, so the idle timer counts the
    ticks since the last pellet (MECHANICS 9.5).
    """

    def __init__(self, level: int) -> None:
        """Start a fresh house for ``level``: all three ghosts wait, counters at 0.

        Ghosts whose personal limit is already reached are released by the
        first call that follows (``tick()`` on the first tick of play).

        Args:
            level: The 1-based level number.

        Raises:
            ValueError: if ``level`` is below 1.
        """
        self.__level = level
        self.__idle_limit = 0
        self.__waiting: list[GhostId] = []
        self.__personal: dict[GhostId, int] = {}
        self.__global: int | None = None  # None while the global counter is off
        self.__idle_ticks = 0
        self.__reset(level)

    @property
    def waiting(self) -> tuple[GhostId, ...]:
        """Return the ghosts still waiting, in release order."""
        return tuple(self.__waiting)

    @property
    def personal_counters(self) -> Mapping[GhostId, int]:
        """Return a snapshot of each ghost's personal pellet counter (MECHANICS 9.3)."""
        return MappingProxyType(dict(self.__personal))

    @property
    def global_counter(self) -> int | None:
        """Return the global pellet counter, or ``None`` while it is off (9.4)."""
        return self.__global

    @property
    def idle_ticks(self) -> int:
        """Return the ticks counted since the last pellet was eaten (9.5)."""
        return self.__idle_ticks

    def on_pellet_eaten(self) -> tuple[GhostId, ...]:
        """Count one eaten pellet and reset the idle timer.

        Returns:
            The ghosts to release now, in release order.
        """
        self.__idle_ticks = 0
        if self.__global is None:
            # MECHANICS 9.3: only the most-preferred waiting ghost counts.
            if self.__waiting:
                self.__personal[self.__waiting[0]] += 1
            return self.__release_by_personal_counter()
        return self.__count_global(self.__global + 1)

    def tick(self) -> tuple[GhostId, ...]:
        """Advance the idle timer by one tick in which no pellet was eaten.

        Returns:
            The ghosts to release now, in release order.
        """
        released: list[GhostId] = []
        self.__idle_ticks += 1
        if self.__idle_ticks >= self.__idle_limit:
            # MECHANICS 9.5: force the most-preferred waiting ghost out.
            self.__idle_ticks = 0
            if self.__waiting:
                released.append(self.__waiting.pop(0))
        if self.__global is None:
            released.extend(self.__release_by_personal_counter())
        return tuple(released)

    def on_life_lost(self) -> tuple[GhostId, ...]:
        """Return all three ghosts to the house and start the global counter.

        Personal counters keep their values while paused (MECHANICS 9.4). The
        idle timer keeps running: only an eaten pellet resets it (9.5).

        Returns:
            The ghosts to release now (none: the global counter starts at 0).
        """
        self.__waiting = list(RELEASE_ORDER)
        self.__global = 0
        return ()

    def admit(self, ghost: GhostId) -> tuple[GhostId, ...]:
        """Make a revived ghost wait in the house again (MECHANICS 9.1).

        Its personal counter keeps its value, so it usually leaves at once.

        Args:
            ghost: The ambusher, flanker or shy ghost; the chaser never waits.

        Returns:
            The ghosts to release now, in release order.

        Raises:
            ValueError: if ``ghost`` is the chaser.
        """
        if ghost not in RELEASE_ORDER:
            msg = f"{ghost} never waits in the house"
            raise ValueError(msg)
        if ghost not in self.__waiting:
            self.__waiting.append(ghost)
            self.__waiting.sort(key=RELEASE_ORDER.index)
        if self.__global is None:
            return self.__release_by_personal_counter()
        return ()

    def restart_level(self, level: int) -> tuple[GhostId, ...]:
        """Start ``level`` with a fresh house: counters reset, global counter off.

        Args:
            level: The 1-based level number.

        Returns:
            The ghosts whose personal limit is already reached, in release order.

        Raises:
            ValueError: if ``level`` is below 1.
        """
        self.__reset(level)
        return self.__release_by_personal_counter()

    def __reset(self, level: int) -> None:
        """Make the house fresh for ``level`` (MECHANICS 9.3: counters reset per level)."""
        self.__idle_limit = house_idle_limit_ticks(level)  # validates the level
        self.__level = level
        self.__waiting = list(RELEASE_ORDER)
        self.__personal = dict.fromkeys(RELEASE_ORDER, 0)
        self.__global = None
        self.__idle_ticks = 0

    def __count_global(self, count: int) -> tuple[GhostId, ...]:
        """Set the global counter to ``count`` and apply its release points (9.4, 12)."""
        self.__global = count
        # Each ghost only if it is still waiting (MECHANICS 9.4).
        released = [ghost for ghost in self.__waiting if GLOBAL_RELEASE_AT[ghost] == count]
        for ghost in released:
            self.__waiting.remove(ghost)
        if count >= GLOBAL_COUNTER_OFF_AT:
            # Bug fix (MECHANICS 12): switch off at 32 even if the shy ghost already
            # left, and let the personal counters resume.
            self.__global = None
            released.extend(self.__release_by_personal_counter())
        return tuple(released)

    def __release_by_personal_counter(self) -> tuple[GhostId, ...]:
        """Release waiting ghosts in order while the active counter reached its limit."""
        released: list[GhostId] = []
        while self.__waiting:
            ghost = self.__waiting[0]
            if self.__personal[ghost] < house_dot_limit(ghost, self.__level):
                break
            released.append(self.__waiting.pop(0))
        return tuple(released)

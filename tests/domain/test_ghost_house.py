"""Tests for the ghost-house release rules (MECHANICS 9.3, 9.4, 9.5, 12)."""

import pytest

from pacman.domain.enums import GhostId
from pacman.domain.ghost_house import GhostHouse

AMBUSHER, FLANKER, SHY = GhostId.AMBUSHER, GhostId.FLANKER, GhostId.SHY
_IDLE_EARLY = 240  # MECHANICS 9.5: 4 s on levels 1-4
_IDLE_LATE = 180  # MECHANICS 9.5: 3 s on levels 5+


def eat(house: GhostHouse, pellets: int) -> list[tuple[int, GhostId]]:
    """Eat ``pellets`` pellets and return (1-based pellet number, ghost) per release."""
    return [(n, ghost) for n in range(1, pellets + 1) for ghost in house.on_pellet_eaten()]


def idle(house: GhostHouse, ticks: int) -> list[tuple[int, GhostId]]:
    """Run ``ticks`` pellet-free ticks and return (1-based tick, ghost) per release."""
    return [(n, ghost) for n in range(1, ticks + 1) for ghost in house.tick()]


def house_after_start(level: int) -> GhostHouse:
    """Return a house for ``level`` with its level-start releases already taken."""
    house = GhostHouse(level)
    house.restart_level(level)
    return house


# MECHANICS 9.3
def test_fresh_house_releases_ghosts_at_limit_zero_on_the_first_tick() -> None:
    house = GhostHouse(1)
    before = house.waiting

    released = house.tick()

    assert (before, released, house.waiting) == (
        (AMBUSHER, FLANKER, SHY),
        (AMBUSHER,),
        (FLANKER, SHY),
    )


@pytest.mark.parametrize(
    ("level", "released", "waiting"),
    [
        (1, (AMBUSHER,), (FLANKER, SHY)),
        (2, (AMBUSHER, FLANKER), (SHY,)),
        (3, (AMBUSHER, FLANKER, SHY), ()),
        (21, (AMBUSHER, FLANKER, SHY), ()),
    ],
)
def test_restart_level_releases_ghosts_whose_limit_is_zero(
    level: int, released: tuple[GhostId, ...], waiting: tuple[GhostId, ...]
) -> None:
    # MECHANICS 9.3 table: ambusher 0; flanker 30/0/0; shy 60/50/0.
    house = GhostHouse(level)

    assert house.restart_level(level) == released
    assert house.waiting == waiting


def test_level_1_releases_flanker_at_30_then_shy_60_pellets_later() -> None:
    # MECHANICS 9.3: only the most-preferred waiting ghost's counter is active.
    house = house_after_start(1)

    assert eat(house, 30 + 60) == [(30, FLANKER), (90, SHY)]
    assert dict(house.personal_counters) == {AMBUSHER: 0, FLANKER: 30, SHY: 60}


def test_only_the_preferred_ghost_counts_pellets() -> None:
    # MECHANICS 9.3
    house = house_after_start(1)
    eat(house, 10)

    assert dict(house.personal_counters) == {AMBUSHER: 0, FLANKER: 10, SHY: 0}


def test_level_2_releases_shy_at_50() -> None:
    # MECHANICS 9.3
    house = house_after_start(2)

    assert eat(house, 50) == [(50, SHY)]


def test_pellets_with_nobody_waiting_release_nothing() -> None:
    house = house_after_start(3)

    assert eat(house, 100) == []


def test_restart_level_resets_counters_and_switches_global_counter_off() -> None:
    # MECHANICS 9.3: counters reset at the start of each level.
    house = house_after_start(1)
    eat(house, 10)
    house.on_life_lost()
    eat(house, 3)

    assert house.restart_level(1) == (AMBUSHER,)
    assert (house.waiting, dict(house.personal_counters), house.global_counter) == (
        (FLANKER, SHY),
        {AMBUSHER: 0, FLANKER: 0, SHY: 0},
        None,
    )


# MECHANICS 9.4
def test_life_lost_returns_ghosts_and_starts_global_counter() -> None:
    house = house_after_start(1)
    eat(house, 30)

    assert house.on_life_lost() == ()
    assert (house.waiting, house.global_counter) == ((AMBUSHER, FLANKER, SHY), 0)


def test_global_counter_releases_at_7_17_32_then_switches_off() -> None:
    house = house_after_start(1)
    house.on_life_lost()

    assert eat(house, 32) == [(7, AMBUSHER), (17, FLANKER), (32, SHY)]
    assert house.global_counter is None


def test_personal_counters_are_paused_and_kept_on_life_lost() -> None:
    # MECHANICS 9.3 (not reset on life lost) and 9.4 (paused, keep their values).
    house = house_after_start(1)
    eat(house, 12)
    house.on_life_lost()
    eat(house, 20)

    assert dict(house.personal_counters) == {AMBUSHER: 0, FLANKER: 12, SHY: 0}


def test_personal_counters_resume_after_the_global_counter_switches_off() -> None:
    # MECHANICS 9.4: at 32 the personal counters resume.
    house = house_after_start(1)
    eat(house, 30)  # flanker out; shy's counter active at 0
    house.on_life_lost()
    eat(house, 32)
    eat(house, 5)

    assert dict(house.personal_counters) == {AMBUSHER: 0, FLANKER: 30, SHY: 0}
    assert house.global_counter is None


def test_global_counter_skips_ghosts_that_already_left() -> None:
    # MECHANICS 9.4: each release only if the ghost is still waiting.
    house = house_after_start(1)
    house.on_life_lost()
    assert idle(house, _IDLE_EARLY) == [(_IDLE_EARLY, AMBUSHER)]

    assert eat(house, 17) == [(17, FLANKER)]


# MECHANICS 12 bug fix
def test_global_counter_switches_off_at_32_even_if_shy_left_before() -> None:
    house = house_after_start(1)
    house.on_life_lost()
    assert eat(house, 17) == [(7, AMBUSHER), (17, FLANKER)]
    assert idle(house, _IDLE_EARLY) == [(_IDLE_EARLY, SHY)]  # shy leaves before 32

    assert eat(house, 15) == []
    assert house.global_counter is None


def test_bug_fix_keeps_a_revived_ghost_from_being_trapped() -> None:
    # MECHANICS 12 and 9.1: with the global counter off, a revived ghost whose
    # personal counter reached its limit leaves at once.
    house = house_after_start(1)
    eat(house, 30 + 60)  # all out; personal counters at their limits
    house.on_life_lost()
    eat(house, 17)
    idle(house, _IDLE_EARLY)  # shy leaves before 32
    eat(house, 15)

    assert house.admit(FLANKER) == (FLANKER,)


def test_revived_ghost_waits_for_the_global_counter_while_it_runs() -> None:
    # MECHANICS 9.1, 9.4
    house = house_after_start(3)
    house.on_life_lost()
    eat(house, 7)

    assert house.admit(AMBUSHER) == ()
    assert house.waiting == (AMBUSHER, FLANKER, SHY)


@pytest.mark.parametrize("life_lost", [False, True])
def test_revived_chaser_is_released_at_once(life_lost: bool) -> None:
    # MECHANICS 9.1: the chaser never waits; it leaves again at once, even
    # while the global counter runs.
    house = house_after_start(1)
    if life_lost:
        house.on_life_lost()
    waiting = house.waiting

    assert house.admit(GhostId.CHASER) == (GhostId.CHASER,)
    assert house.waiting == waiting


# MECHANICS 9.5
@pytest.mark.parametrize(("level", "limit"), [(1, _IDLE_EARLY), (4, _IDLE_EARLY), (5, _IDLE_LATE)])
def test_idle_timer_releases_preferred_ghost_and_restarts(level: int, limit: int) -> None:
    house = GhostHouse(level)
    house.on_life_lost()  # all three wait at every level

    assert idle(house, 3 * limit) == [(limit, AMBUSHER), (2 * limit, FLANKER), (3 * limit, SHY)]


def test_every_pellet_resets_the_idle_timer() -> None:
    house = house_after_start(1)
    idle(house, _IDLE_EARLY - 1)
    house.on_pellet_eaten()

    assert idle(house, _IDLE_EARLY - 1) == []
    assert house.idle_ticks == _IDLE_EARLY - 1
    assert idle(house, 1) == [(1, FLANKER)]


def test_idle_release_passes_the_active_counter_to_the_next_ghost() -> None:
    # MECHANICS 9.3 and 9.5: the shy ghost's counter becomes active.
    house = house_after_start(1)
    eat(house, 5)
    idle(house, _IDLE_EARLY)
    eat(house, 4)

    assert dict(house.personal_counters) == {AMBUSHER: 0, FLANKER: 5, SHY: 4}


def test_ghost_at_its_limit_leaves_when_the_global_counter_switches_off() -> None:
    # MECHANICS 9.3 (released immediately if already reached) and 9.4 (resume at 32).
    house = house_after_start(1)
    house.on_life_lost()
    eat(house, 7)  # ambusher out
    house.admit(AMBUSHER)  # revived; waits while the global counter runs

    assert eat(house, 32 - 7) == [(10, FLANKER), (25, SHY), (25, AMBUSHER)]


def test_life_lost_keeps_the_idle_timer_running() -> None:
    # MECHANICS 9.5: only an eaten pellet resets the timer.
    house = house_after_start(1)
    idle(house, 100)
    house.on_life_lost()

    assert house.idle_ticks == 100


def test_level_below_one_is_rejected() -> None:
    with pytest.raises(ValueError, match="level"):
        GhostHouse(0)

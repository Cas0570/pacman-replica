from collections.abc import Callable

from pacman.config.constants import (
    DOT_COUNT,
    DOT_POINTS,
    ENERGIZER_COUNT,
    ENERGIZER_PAUSE_TICKS,
    ENERGIZER_POINTS,
    HOUSE_EXIT,
    HOUSE_SLOT_CENTER,
    HOUSE_SLOT_LEFT,
    HOUSE_SLOT_RIGHT,
    PLAYER_START,
    SCREEN_WIDTH,
    TICK_RATE,
    TILE_SIZE,
    TUNNEL_HIDDEN_TILES,
    TUNNEL_ROW,
)
from pacman.core.direction import TIE_BREAK_ORDER, Direction
from pacman.core.geometry import TilePos
from pacman.core.intent import NO_INTENT, Intent
from pacman.domain.actors.ghosts.states import Roaming
from pacman.domain.enums import GhostId, GhostMode, PelletKind
from pacman.domain.events import DomainEvent, EnergizerEaten, ModeChanged, PelletEaten
from pacman.domain.maze import Maze
from pacman.domain.world import World

# The player starts on tile (13, 26) facing left (MECHANICS 1.2).
_ROW_ABOVE = "#" * 28
_DOT_ROW = "#" + "." * 12 + "  " + "." * 12 + "#"
_ENERGIZER_ROW = "#" + "." * 11 + "o" + "  " + "." * 12 + "#"
_WRAP_OFFSET_COLS = TUNNEL_HIDDEN_TILES
_WRAP_COLS = SCREEN_WIDTH // TILE_SIZE + 2 * TUNNEL_HIDDEN_TILES
_TICK_LIMIT = 20_000
_TUNNEL_CROSSING_TICKS = 40  # about 40 px at 80 % speed: through the wrap


def _world(row: str) -> World:
    return World(Maze.from_rows((_ROW_ABOVE, row, _ROW_ABOVE), row_offset=25))


def _step_until_event(world: World, intent: Intent = NO_INTENT) -> list[DomainEvent]:
    for _ in range(20):
        events = world.step(intent)
        if events:
            return events
    raise AssertionError("no event within 20 ticks")


def test_step_eats_a_dot_and_emits_pellet_eaten() -> None:
    # MECHANICS 4.5, 11.1
    world = _world(_DOT_ROW)
    remaining = world.pellets.remaining

    events = _step_until_event(world)

    assert events == [PelletEaten(PelletKind.DOT, DOT_POINTS, world.player.position)]
    assert world.player.tile == TilePos(12, 26)
    assert world.score == DOT_POINTS
    assert world.pellets.remaining == remaining - 1


def test_dot_starts_a_one_tick_eating_pause() -> None:
    # MECHANICS 4.5: skip movement for 1 tick after a dot.
    world = _world(_DOT_ROW)
    _step_until_event(world)
    eaten_at = world.player.position

    world.step(NO_INTENT)
    paused_at = world.player.position
    world.step(NO_INTENT)

    assert (paused_at, world.player.position.x < eaten_at.x) == (eaten_at, True)


def test_energizer_scores_fifty_and_pauses_three_ticks() -> None:
    # MECHANICS 4.5, 11.1
    world = _world(_ENERGIZER_ROW)

    events = _step_until_event(world)
    eaten_at = world.player.position
    paused = []
    for _ in range(ENERGIZER_PAUSE_TICKS):
        world.step(NO_INTENT)
        paused.append(world.player.position)
    world.step(NO_INTENT)

    assert events == [
        PelletEaten(PelletKind.ENERGIZER, ENERGIZER_POINTS, eaten_at),
        EnergizerEaten(eaten_at),
    ]
    assert world.score == ENERGIZER_POINTS
    assert paused == [eaten_at] * ENERGIZER_PAUSE_TICKS
    assert world.player.position != eaten_at


def test_score_keeps_running_over_several_pellets() -> None:
    # MECHANICS 11.1
    world = _world(_DOT_ROW)

    _step_until_event(world)
    _step_until_event(world)

    assert world.score == 2 * DOT_POINTS


def test_intent_direction_steers_the_player() -> None:
    # MECHANICS 4.1: reversing is allowed at any time.
    world = _world(_DOT_ROW)

    world.step(Intent(direction=Direction.RIGHT))

    assert world.player.direction is Direction.RIGHT
    assert world.player.position.x > PLAYER_START.x


def test_empty_start_tiles_emit_no_events() -> None:
    # MECHANICS 1.2: the player starts between two pellet-free tiles.
    world = World(Maze.classic())

    assert world.step(NO_INTENT) == []


def _first_step(world: World, is_goal: Callable[[TilePos], bool]) -> Direction:
    """Return the first step of a breadth-first path to the nearest goal tile."""
    start = world.player.tile
    first_steps: dict[TilePos, Direction | None] = {start: None}
    frontier = [start]
    while frontier:
        next_frontier = []
        for tile in frontier:
            step = first_steps[tile]
            if step is not None and is_goal(tile):
                return step
            for direction in TIE_BREAK_ORDER:
                neighbor = tile.step(direction)
                if neighbor.row == TUNNEL_ROW:
                    col = (neighbor.col + _WRAP_OFFSET_COLS) % _WRAP_COLS - _WRAP_OFFSET_COLS
                    neighbor = TilePos(col, neighbor.row)
                if neighbor not in first_steps and world.maze.is_passable_for_player(neighbor):
                    first_steps[neighbor] = step or direction
                    next_frontier.append(neighbor)
        frontier = next_frontier
    raise AssertionError("no reachable goal")


def test_player_can_clear_every_pellet_of_the_classic_maze() -> None:
    # MECHANICS 1.1, 4.5, 11.1: steering reaches and eats every pellet once.
    world = World(Maze.classic())
    eaten = 0
    for _ in range(_TICK_LIMIT):
        if world.pellets.is_cleared:
            break
        direction = _first_step(world, world.pellets.has_pellet)
        events = world.step(Intent(direction=direction))
        eaten += sum(isinstance(event, PelletEaten) for event in events)

    assert world.pellets.is_cleared
    assert eaten == DOT_COUNT + ENERGIZER_COUNT
    assert world.score == DOT_COUNT * DOT_POINTS + ENERGIZER_COUNT * ENERGIZER_POINTS


def test_player_can_be_steered_through_the_tunnel() -> None:
    # MECHANICS 1.3: leaving on the left re-enters on the right.
    world = World(Maze.classic())
    tunnel_mouth = TilePos(1, TUNNEL_ROW)
    for _ in range(_TICK_LIMIT):
        if world.player.tile == tunnel_mouth:
            break
        world.step(Intent(direction=_first_step(world, tunnel_mouth.__eq__)))

    xs = []
    for _ in range(_TUNNEL_CROSSING_TICKS):
        world.step(Intent(direction=Direction.LEFT))
        xs.append(world.player.position.x)

    assert world.player.tile.row == TUNNEL_ROW
    assert min(xs) < 0
    assert xs[-1] > SCREEN_WIDTH - TILE_SIZE


# T404: ghosts roam the world under the mode controller.
_SCATTER_TICKS_L1 = 7 * 60  # MECHANICS 7: first scatter phase on level 1
_TEMP_RELEASE_TICKS = 4 * TICK_RATE  # T405 temporary release interval


def test_world_starts_the_ghosts_at_their_start_poses_in_personality_order() -> None:
    # MECHANICS 1.2 start poses, 2.1 step 5 order.
    world = World(Maze.classic())

    poses = [(ghost.position, ghost.direction) for ghost in world.ghosts.values()]

    assert list(world.ghosts) == [GhostId.CHASER, GhostId.AMBUSHER, GhostId.FLANKER, GhostId.SHY]
    assert poses == [
        (HOUSE_EXIT, Direction.LEFT),
        (HOUSE_SLOT_CENTER, Direction.DOWN),
        (HOUSE_SLOT_LEFT, Direction.UP),
        (HOUSE_SLOT_RIGHT, Direction.UP),
    ]
    assert [ghost.is_waiting for ghost in world.ghosts.values()] == [False, True, True, True]
    assert world.mode is GhostMode.SCATTER


def test_ghosts_move_every_tick_of_play() -> None:
    # MECHANICS 9.2: the roaming chaser leaves the exit point, waiting ghosts bounce.
    world = World(Maze.classic())
    start = [ghost.position for ghost in world.ghosts.values()]

    for _ in range(TILE_SIZE * 4):
        world.step(NO_INTENT)

    assert all(g.position != s for g, s in zip(world.ghosts.values(), start, strict=True))


def _waiting_ids(world: World) -> list[GhostId]:
    return [ghost_id for ghost_id, ghost in world.ghosts.items() if ghost.is_waiting]


def test_temporary_rule_releases_one_ghost_every_four_seconds() -> None:
    # T405 temporary release rule (replaced by the house rules in T406).
    world = World(Maze.classic())
    waiting = []
    for _ in range(3):
        for _ in range(_TEMP_RELEASE_TICKS):
            world.step(NO_INTENT)
        waiting.append(_waiting_ids(world))

    assert waiting == [[GhostId.FLANKER, GhostId.SHY], [GhostId.SHY], []]


def test_released_ghost_leaves_the_house_and_roams() -> None:
    # MECHANICS 9.6: the ambusher is released first and exits facing LEFT.
    world = World(Maze.classic())
    ambusher = world.ghosts[GhostId.AMBUSHER]
    for _ in range(_TEMP_RELEASE_TICKS):
        world.step(NO_INTENT)
    for _ in range(_TICK_LIMIT):
        if ambusher.position == HOUSE_EXIT:
            break
        world.step(NO_INTENT)

    assert (ambusher.position, ambusher.direction) == (HOUSE_EXIT, Direction.LEFT)
    assert isinstance(ambusher.state, Roaming)


def test_scatter_targets_are_the_corner_tiles() -> None:
    # MECHANICS 6.1
    world = World(Maze.classic())

    assert dict(world.ghost_targets()) == {
        GhostId.CHASER: TilePos(25, 0),
        GhostId.AMBUSHER: TilePos(2, 0),
        GhostId.FLANKER: TilePos(27, 35),
        GhostId.SHY: TilePos(0, 35),
    }


def test_mode_change_is_emitted_and_reverses_every_ghost() -> None:
    # MECHANICS 7 and 5.4: the first scatter ends after 7 s with a forced reversal.
    world = World(Maze.classic())
    for _ in range(_SCATTER_TICKS_L1 - 1):
        assert not any(isinstance(event, ModeChanged) for event in world.step(NO_INTENT))
    before = {ghost_id: ghost.direction for ghost_id, ghost in world.ghosts.items()}

    events = world.step(NO_INTENT)

    assert ModeChanged(GhostMode.CHASE) in events
    assert world.mode is GhostMode.CHASE
    outside = {GhostId.CHASER, GhostId.AMBUSHER}
    assert _waiting_ids(world) == [GhostId.FLANKER, GhostId.SHY]
    for ghost_id in outside:
        ghost = world.ghosts[ghost_id]
        assert ghost.reversal_pending or ghost.direction is before[ghost_id].opposite


def test_ghost_inside_during_a_mode_change_exits_facing_right() -> None:
    # MECHANICS 9.6, 5.4: the flanker waits through the 7 s mode change.
    world = World(Maze.classic())
    flanker = world.ghosts[GhostId.FLANKER]
    for _ in range(_TICK_LIMIT):
        if not flanker.is_waiting and flanker.position == HOUSE_EXIT:
            break
        world.step(NO_INTENT)

    assert (flanker.position, flanker.direction) == (HOUSE_EXIT, Direction.RIGHT)


def test_chase_targets_follow_the_player() -> None:
    # MECHANICS 6.2: the chaser targets the player's tile in chase mode.
    world = World(Maze.classic())
    for _ in range(_SCATTER_TICKS_L1):
        world.step(NO_INTENT)

    assert world.ghost_targets()[GhostId.CHASER] == world.player.tile

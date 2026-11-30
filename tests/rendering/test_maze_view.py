from pacman.config.constants import ENERGIZER_BLINK_TICKS, MAZE_FLASH_TICKS
from pacman.core.geometry import TilePos
from pacman.domain.maze import Maze
from pacman.domain.pellets import PelletField
from pacman.rendering.maze_view import MazeView, PelletView
from pacman.rendering.screen import VirtualScreen
from pacman.resources.theme import DEFAULT_THEME, ThemeLoader


def test_maze_view_draws_wall_edges_and_door_with_four_flashes() -> None:
    # ASSETS 3.2 and MECHANICS 2.2
    maze = Maze.from_rows(("#####", "#. .#", "##-##", "##H##"), row_offset=0)
    theme = ThemeLoader.load(DEFAULT_THEME)
    view = MazeView(maze, theme)
    surface = VirtualScreen().surface
    edge = (12, 8)
    door = (20, 20)
    colors = theme.colors

    view.draw(surface)
    assert surface.get_at(edge)[:3] == colors["wall"]
    assert surface.get_at(door)[:3] == colors["door"]
    assert surface.get_at((16, 12))[:3] == colors["background"]

    view.set_flashing(True)
    flashes = []
    for _ in range(MAZE_FLASH_TICKS):
        view.draw(surface)
        flashes.append(surface.get_at(edge)[:3])
        assert surface.get_at(door)[:3] == colors["door"]
        view.update()
    assert flashes == ([colors["wall_flash"]] * 12 + [colors["wall"]] * 12) * 4

    view.set_flashing(False)
    view.draw(surface)
    assert surface.get_at(edge)[:3] == colors["wall"]


def test_pellet_view_blinks_and_draws_the_live_field() -> None:
    # ASSETS 3.2
    maze = Maze.from_rows((".o",), row_offset=1)
    pellets = PelletField.from_maze(maze)
    theme = ThemeLoader.load(DEFAULT_THEME)
    view = PelletView(pellets, theme)
    surface = VirtualScreen().surface
    pellet = theme.colors["pellet"]

    def draw(tick: int) -> set[tuple[int, int]]:
        surface.fill("black")
        view.draw(surface, tick)
        return {
            (x, y) for x in range(16) for y in range(8, 17) if surface.get_at((x, y))[:3] == pellet
        }

    dot = {(2, 11), (3, 11), (2, 12), (3, 12)}
    visible = draw(ENERGIZER_BLINK_TICKS - 1)
    energizer = visible - dot
    assert {min(x for x, _ in energizer), max(x for x, _ in energizer)} == {7, 14}
    assert {min(y for _, y in energizer), max(y for _, y in energizer)} == {8, 15}
    assert (11, 12) in energizer
    assert draw(ENERGIZER_BLINK_TICKS) == dot
    assert draw(ENERGIZER_BLINK_TICKS * 2) == visible

    pellets.eat(TilePos(0, 1))
    pellets.eat(TilePos(1, 1))
    assert draw(0) == set()

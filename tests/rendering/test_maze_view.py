import dataclasses

import pygame

from pacman.config.constants import (
    ENERGIZER_BLINK_TICKS,
    MAZE_FLASH_TICKS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)
from pacman.core.geometry import TilePos
from pacman.domain.maze import Maze
from pacman.domain.pellets import PelletField
from pacman.rendering.maze_view import MazeView, PelletView
from pacman.rendering.screen import VirtualScreen
from pacman.resources.theme import DEFAULT_THEME, ThemeLoader


def test_maze_view_draws_wall_edges_and_door_with_four_flashes() -> None:
    # ASSETS 3.2 and MECHANICS 2.2
    maze = Maze.from_rows(("#####", "#. .#", "##-##", "##H##"), row_offset=0)
    theme = dataclasses.replace(ThemeLoader.load(DEFAULT_THEME), maze_image=None)
    view = MazeView(maze, theme)
    surface = VirtualScreen().surface
    edge = (12, 6)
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
    theme = dataclasses.replace(ThemeLoader.load(DEFAULT_THEME), maze_image=None)
    view = PelletView(pellets, theme)
    surface = VirtualScreen().surface
    pellet = theme.colors["pellet"]

    def draw(tick: int) -> set[tuple[int, int]]:
        surface.fill("black")
        view.draw(surface, tick)
        return {
            (x, y) for x in range(16) for y in range(8, 17) if surface.get_at((x, y))[:3] == pellet
        }

    dot = {(3, 11), (4, 11), (3, 12), (4, 12)}
    visible = draw(ENERGIZER_BLINK_TICKS - 1)
    energizer = visible - dot
    assert {min(x for x, _ in energizer), max(x for x, _ in energizer)} == {8, 15}
    assert {min(y for _, y in energizer), max(y for _, y in energizer)} == {8, 15}
    assert (11, 12) in energizer
    assert draw(ENERGIZER_BLINK_TICKS) == dot
    assert draw(ENERGIZER_BLINK_TICKS * 2) == visible

    pellets.eat(TilePos(0, 1))
    pellets.eat(TilePos(1, 1))
    assert draw(0) == set()


def test_dots_are_centered_in_the_drawn_corridor() -> None:
    # ASSETS 3.2: measure rendered pixels, free space between wall lines.
    maze = Maze.from_rows(("###", "#.#", "###"), row_offset=0)
    theme = dataclasses.replace(ThemeLoader.load(DEFAULT_THEME), maze_image=None)
    surface = VirtualScreen().surface
    MazeView(maze, theme).draw(surface)
    wall, y = theme.colors["wall"], 12
    free = [x for x in range(6, 18) if surface.get_at((x, y))[:3] != wall]
    assert (min(free), max(free)) == (7, 16)  # 10 free columns, centre 11.5

    pellets = PelletField.from_maze(maze)
    PelletView(pellets, theme).draw(surface, 0)
    dot = [x for x in range(8, 16) if surface.get_at((x, y))[:3] == theme.colors["pellet"]]
    assert (min(dot) + max(dot)) / 2 == (min(free) + max(free)) / 2


def test_wall_outline_is_inset_and_corners_are_bevelled() -> None:
    # ASSETS 3.2: lines sit _WALL_INSET (1) px inside the wall tile, so the 8 px tile shows a
    # 10 px corridor; right-angle turns lose their corner pixel.
    maze = Maze.from_rows(("###", "#.#", "###"), row_offset=0)
    theme = dataclasses.replace(ThemeLoader.load(DEFAULT_THEME), maze_image=None)
    surface = VirtualScreen().surface
    MazeView(maze, theme).draw(surface)
    wall = theme.colors["wall"]

    def is_wall(x: int, y: int) -> bool:
        return surface.get_at((x, y))[:3] == wall

    assert not is_wall(6, 6)  # outer top-left corner pixel removed
    assert is_wall(7, 6) and is_wall(6, 7)  # its neighbours touch diagonally
    assert is_wall(16, 6) and is_wall(7, 17) and is_wall(17, 16)
    assert not any(is_wall(x, 12) for x in range(7, 17))


def test_theme_maze_image_replaces_generated_walls_and_flashes() -> None:
    # T707 / D-050: optional wall artwork; flash recolours it.
    maze = Maze.from_rows(("#####", "#. .#", "##-##", "##H##"), row_offset=0)
    base = ThemeLoader.load(DEFAULT_THEME)
    image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    image.set_at((3, 3), (1, 2, 3, 255))
    theme = dataclasses.replace(base, maze_image=image)
    view = MazeView(maze, theme)
    surface = VirtualScreen().surface
    view.draw(surface)
    assert tuple(surface.get_at((3, 3)))[:3] == (1, 2, 3)
    assert tuple(surface.get_at((12, 6)))[:3] == base.colors["background"]
    view.set_flashing(True)
    view.draw(surface)
    assert tuple(surface.get_at((3, 3)))[:3] == base.colors["wall_flash"]


def test_placeholder_maze_png_renders_like_the_generated_walls() -> None:
    # D-051: maze.png and the code fallback draw identical classic-maze walls.
    maze = Maze.classic()
    packaged = ThemeLoader.load(DEFAULT_THEME)
    generated = dataclasses.replace(packaged, maze_image=None)
    from_png, from_code = VirtualScreen().surface, VirtualScreen().surface
    MazeView(maze, packaged).draw(from_png)
    MazeView(maze, generated).draw(from_code)
    assert pygame.image.tobytes(from_png, "RGB") == pygame.image.tobytes(from_code, "RGB")


def test_manifest_door_offset_moves_the_door_bar_down() -> None:
    maze = Maze.from_rows(("#####", "#. .#", "##-##", "##H##"), row_offset=0)
    theme = ThemeLoader.load(DEFAULT_THEME)
    shifted = dataclasses.replace(
        theme, manifest=dataclasses.replace(theme.manifest, door_offset_y=2), maze_image=None
    )
    surface = VirtualScreen().surface

    MazeView(maze, shifted).draw(surface)

    door = shifted.colors["door"]
    assert surface.get_at((20, 19))[:3] != door
    assert surface.get_at((20, 21))[:3] == door
    assert surface.get_at((20, 22))[:3] == door
    assert surface.get_at((20, 23))[:3] != door

import pygame
import pytest

from pacman.rendering.screen import VirtualScreen


@pytest.mark.parametrize(
    ("window_size", "expected"),
    [
        ((672, 864), (0, 0, 672, 864)),
        ((701, 900), (14, 18, 672, 864)),
        ((800, 600), (176, 12, 448, 576)),
        ((1344, 1728), (112, 144, 1120, 1440)),
        ((223, 288), (111, 144, 0, 0)),
    ],
)
def test_viewport(window_size: tuple[int, int], expected: tuple[int, int, int, int]) -> None:
    assert VirtualScreen.viewport(window_size) == pygame.Rect(expected)


def test_present_centers_scaled_canvas_with_black_borders() -> None:
    screen = VirtualScreen()
    screen.surface.fill("white")
    window = pygame.Surface((450, 578))
    window.fill("red")

    screen.present(window)

    assert window.get_at((0, 0)) == pygame.Color("black")
    assert window.get_at((1, 1)) == pygame.Color("white")
    assert window.get_at((448, 576)) == pygame.Color("white")
    assert window.get_at((449, 577)) == pygame.Color("black")

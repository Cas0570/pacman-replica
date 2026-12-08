import os
import subprocess
import sys
import warnings
from pathlib import Path

import pygame
import pytest

from pacman.app import App, main


def test_window_quits_on_close(monkeypatch: pytest.MonkeyPatch) -> None:
    def get_events() -> list[pygame.event.Event]:
        window = pygame.display.get_surface()
        assert window is not None
        assert window.get_size() == (672, 864)
        assert window.get_flags() & pygame.RESIZABLE
        return [pygame.event.Event(pygame.QUIT)]

    monkeypatch.setattr(pygame.event, "get", get_events)
    App().run()
    assert not pygame.display.get_init()


def test_escape_never_quits_and_leave_game_does(monkeypatch: pytest.MonkeyPatch) -> None:
    key = pygame.event.Event
    batches = [
        [key(pygame.KEYDOWN, key=pygame.K_ESCAPE)],  # menu: nothing
        [key(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
        [key(pygame.KEYDOWN, key=pygame.K_UP)],  # wraps to Leave game
        [key(pygame.KEYDOWN, key=pygame.K_RETURN)],
    ]
    served: list[int] = []

    def get_events() -> list[pygame.event.Event]:
        served.append(1)
        assert batches, "the loop kept running after Leave game"
        return batches.pop(0)

    monkeypatch.setattr(pygame.event, "get", get_events)
    App().run()
    assert len(served) == 4
    assert not pygame.display.get_init()


def test_mouse_click_in_window_presses_button(monkeypatch: pytest.MonkeyPatch) -> None:
    # Scale 3: the Leave button (index 3) spans logical x 48..176, y 200..224.
    batches = [[pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(3 * 100, 3 * 210), button=1)]]

    def get_events() -> list[pygame.event.Event]:
        assert batches
        return batches.pop(0)

    monkeypatch.setattr(pygame.event, "get", get_events)
    App().run()
    assert not batches


def test_cli_caps_startup_scale_at_five(monkeypatch: pytest.MonkeyPatch) -> None:
    set_mode = pygame.display.set_mode

    def record_set_mode(size: tuple[int, int], flags: int) -> pygame.Surface:
        assert size == (1120, 1440)
        window = set_mode(size, flags)
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        return window

    monkeypatch.setattr(pygame.display, "set_mode", record_set_mode)
    assert main(["--scale", "8"]) == 0


def test_cli_captures_seeded_pattern_after_exact_ticks(tmp_path: Path) -> None:
    env = {**os.environ, "SDL_VIDEODRIVER": "dummy"}
    console_script = Path(sys.executable).with_name("pacman")
    for command, ticks, marker_x in (
        ([sys.executable, "-m", "pacman"], "0", 217),
        ([str(console_script)], "2", 9),
    ):
        screenshot = tmp_path / f"pattern-{ticks}.png"
        result = subprocess.run(
            [
                *command,
                "--scale",
                "2",
                "--seed",
                "0",
                "--test-pattern",
                "--screenshot",
                str(screenshot),
                "--ticks",
                ticks,
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert screenshot.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        image = pygame.image.load(screenshot)
        assert image.get_size() == (224, 288)
        assert image.get_at((marker_x, 145)) == pygame.Color("#ffad70")


@pytest.mark.filterwarnings("error")
def test_window_fits_whole_scale_after_os_resize(monkeypatch: pytest.MonkeyPatch) -> None:
    set_mode = pygame.display.set_mode
    requested_sizes: list[tuple[int, int]] = []

    def constrained_set_mode(size: tuple[int, int], flags: int) -> pygame.Surface:
        requested_sizes.append(size)
        if size == (896, 1152):
            warnings.warn(
                "Requested window was forcibly resized by the OS.", RuntimeWarning, stacklevel=2
            )
            size = (896, 1128)
        return set_mode(size, flags)

    def get_events() -> list[pygame.event.Event]:
        window = pygame.display.get_surface()
        assert window is not None
        assert window.get_size() == (672, 864)
        return [pygame.event.Event(pygame.QUIT)]

    monkeypatch.setattr(pygame.display, "set_mode", constrained_set_mode)
    monkeypatch.setattr(pygame.event, "get", get_events)
    App(scale=4).run()
    assert requested_sizes == [(896, 1152), (672, 864)]

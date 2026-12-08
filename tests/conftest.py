"""Shared pytest configuration.

Forces SDL to use dummy video/audio drivers so tests that touch pygame run
headless (CI, Claude Code sandbox) without opening a window or a sound device.
"""

import os
from pathlib import Path

import pytest

from pacman.config import settings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


@pytest.fixture(autouse=True)
def _isolated_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep tests away from the real ~/.pacman-replica/settings.json and replays."""
    monkeypatch.setattr(settings, "SETTINGS_PATH", tmp_path / "default-settings.json")
    monkeypatch.setattr(settings, "REPLAY_DIR", tmp_path / "default-replays")

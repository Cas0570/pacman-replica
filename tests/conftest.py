"""Shared pytest configuration.

Forces SDL to use dummy video/audio drivers so tests that touch pygame run
headless (CI, Claude Code sandbox) without opening a window or a sound device.
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

"""WAV format checks for the packaged placeholder theme sounds (ASSETS 2, 3)."""

import json
import wave
from importlib import resources
from itertools import pairwise
from pathlib import Path

import pytest

from tools.make_placeholder_sounds import SOUND_KEYS, render

_FOLDER = Path(str(resources.files("pacman.assets.themes").joinpath("placeholder")))
_LOOPS = ("fright_loop", "eyes_loop", "siren_1", "siren_2", "siren_3", "siren_4", "siren_5")


def test_manifest_lists_every_sound_key() -> None:
    sounds = json.loads((_FOLDER / "manifest.json").read_text(encoding="utf-8"))["sounds"]
    assert set(sounds) == set(SOUND_KEYS)


@pytest.mark.parametrize("key", SOUND_KEYS)
def test_wav_format_and_length(key: str) -> None:
    # ASSETS 2: 16-bit PCM mono 22 050 Hz; T601: one-shots <= 2 s, game_start <= 4 s.
    with wave.open(str(_FOLDER / f"{key}.wav"), "rb") as sound:
        assert sound.getnchannels() == 1
        assert sound.getsampwidth() == 2
        assert sound.getframerate() == 22_050
        seconds = sound.getnframes() / sound.getframerate()
        assert 0 < seconds <= (4.0 if key == "game_start" else 2.0)
        assert any(sound.readframes(sound.getnframes()))


def test_packaged_files_match_generator() -> None:
    for key, frames in render().items():
        with wave.open(str(_FOLDER / f"{key}.wav"), "rb") as sound:
            assert sound.readframes(sound.getnframes()) == frames


def test_generation_is_deterministic() -> None:
    assert render() == render()


@pytest.mark.parametrize("key", _LOOPS)
def test_loops_join_without_a_jump(key: str) -> None:
    pcm = render()[key]
    samples = [int.from_bytes(pcm[i : i + 2], "little", signed=True) for i in range(0, len(pcm), 2)]
    steps = [abs(b - a) for a, b in pairwise(samples)]
    assert abs(samples[0] - samples[-1]) <= 2 * max(steps)

"""Unit tests for the original-sound build helpers; no local theme or audio is read (D-060)."""

import array
import json
from importlib.resources import files
from pathlib import Path

import pytest

from tools.make_original_sounds import (
    SOURCE_MAP,
    SoundBuildError,
    blips,
    build_sounds,
    find_sources,
    normalize,
    trim,
)


def _samples(*values: int) -> array.array[int]:
    return array.array("h", values)


def test_trim_drops_silence_on_both_sides() -> None:
    clip = _samples(0, 3, 0, 500, -800, 0, 0)
    assert tuple(trim(clip)) == (500, -800)


def test_trim_of_silence_is_empty() -> None:
    assert len(trim(_samples(0, 1, -2))) == 0


def test_blips_split_on_long_silence() -> None:
    gap = [0] * 500
    clip = _samples(*([400] * 20), *gap, *([-600] * 10), *gap)
    runs = blips(clip)
    assert [len(run) for run in runs] == [20, 10]


def test_normalize_scales_peak() -> None:
    assert tuple(normalize(_samples(100, -200), peak=1000)) == (500, -1000)


def test_find_sources_reads_number_prefix(tmp_path: Path) -> None:
    (tmp_path / "02. Start Music.mp3").write_bytes(b"")
    (tmp_path / "notes.mp3").write_bytes(b"")
    assert list(find_sources(tmp_path)) == [2]


def test_every_mapped_key_is_a_manifest_sound() -> None:
    manifest = files("pacman.assets.themes").joinpath("placeholder/manifest.json")
    sounds = json.loads(manifest.read_text(encoding="utf-8"))["sounds"]
    assert set(SOURCE_MAP) | {"energizer"} == set(sounds)


def test_build_requires_a_theme_folder(tmp_path: Path) -> None:
    with pytest.raises(SoundBuildError):
        build_sounds(tmp_path, tmp_path / "missing")


def test_missing_sources_keep_the_placeholder(tmp_path: Path) -> None:
    (tmp_path / "manifest.json").write_text("{}", encoding="utf-8")
    kept = build_sounds(tmp_path / "empty", tmp_path)
    assert set(kept) == {*SOURCE_MAP, "energizer"}

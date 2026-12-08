"""Unit tests for the original-theme build helpers; no local theme or source art is read (D-055)."""

import io
import json
import zipfile
from pathlib import Path

import pygame
import pytest

from pacman.resources.manifest import ThemeManifest
from tools.make_original_theme import blank_unused, main, used_rects


def _manifest() -> dict[str, object]:
    return {
        "sprite_sheet": {"file": "s.png", "frame_size": [16, 16]},
        "animations": {
            "a": {"frames": [[0, 0], [1, 0]]},
            "b": {"frames": [[2, 1]]},
        },
        "points": {"200": [0, 40, 15, 7]},
        "pellet_sprites": {"dot": {"rect": [0, 48, 8, 8], "offset": [0, 0]}},
    }


def test_used_rects_cover_frames_points_and_pellets() -> None:
    rects = used_rects(_manifest())
    assert pygame.Rect(16, 0, 16, 16) in rects
    assert pygame.Rect(32, 16, 16, 16) in rects
    assert pygame.Rect(0, 40, 15, 7) in rects
    assert pygame.Rect(0, 48, 8, 8) in rects
    assert len(rects) == 5


def test_blank_unused_keeps_only_used_pixels() -> None:
    sheet = pygame.Surface((64, 64), pygame.SRCALPHA)
    sheet.fill((255, 0, 0, 255))
    rects = used_rects(_manifest())
    blank_unused(sheet, rects)
    for y in range(64):
        for x in range(64):
            used = any(r.collidepoint(x, y) for r in rects)
            assert (tuple(sheet.get_at((x, y))) == (255, 0, 0, 255)) == used
            assert used or sheet.get_at((x, y))[3] == 0


# --- T709: zip-based build with synthetic source art ---------------------------------------------

_BLOCK_COLORS = [(10 * (i + 1), 20, 200 - 10 * i) for i in range(7)]


def _synthetic_sprites() -> pygame.Surface:
    sheet = pygame.Surface((680, 248))
    sheet.fill((0, 0, 0))
    for x in range(10, 70):  # a wall line of at least 40 pixels
        sheet.set_at((x, 30), (33, 33, 255))
    sheet.set_at((100, 85), (255, 183, 255))  # door
    for x, y in ((11, 11), (12, 11), (11, 12), (12, 12)):  # dot
        sheet.set_at((x, y), (255, 183, 174))
    for x in range(16, 24):  # energizer block
        for y in range(16, 24):
            sheet.set_at((x, y), (255, 183, 174))
    sheet.set_at((460, 4), (200, 0, 0))  # a sprite pixel
    return sheet


def _synthetic_font() -> pygame.Surface:
    font = pygame.Surface((128, 224))
    font.fill((0, 0, 0))
    for block, color in enumerate(_BLOCK_COLORS):
        top = block * 32
        font.set_at((1, top + 1), color)  # glyph 'A'
        font.set_at((9, top + 1), color)  # glyph 'B'
        font.set_at((121, top + 1), color)  # blank cell right of 'O': never kept
        font.set_at((1, top + 25), color)  # the logo row: never kept
        font.set_at((100, top + 9), color)  # a cell for a char the game never draws
    return font


def _write_zip(path: Path, members: dict[str, pygame.Surface]) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        for name, image in members.items():
            buffer = io.BytesIO()
            pygame.image.save(image, buffer, "x.png")
            archive.writestr(name, buffer.getvalue())


def test_build_from_a_zip_makes_a_loadable_theme_with_blocks(tmp_path: Path) -> None:
    source = tmp_path / "source.zip"
    _write_zip(source, {"sprites.png": _synthetic_sprites(), "font.png": _synthetic_font()})
    target = tmp_path / "themes" / "original"

    main([str(source), str(target)])

    manifest = ThemeManifest.from_dict(json.loads((target / "manifest.json").read_text()), target)
    assert list(manifest.font.blocks.values()) == [0, 4, 8, 12, 16, 20, 24]
    assert manifest.colors["text"] == "#0A14C8"
    assert manifest.colors["text_accent"] == "#46148C"
    font = pygame.image.load(str(target / "font.png"))
    assert font.get_at((1, 1)).a == 255  # 'A' kept
    assert font.get_at((121, 1)).a == 0  # blank cell dropped
    assert font.get_at((1, 25)).a == 0  # the logo row dropped
    assert font.get_at((100, 9)).a == 0  # unused glyph dropped
    assert not list(tmp_path.joinpath("themes").glob(".original-build-*"))


def test_build_accepts_a_folder_with_both_files(tmp_path: Path) -> None:
    source = tmp_path / "src"
    source.mkdir()
    pygame.image.save(_synthetic_sprites(), str(source / "sprites.png"))
    pygame.image.save(_synthetic_font(), str(source / "font.png"))

    main([str(source), str(tmp_path / "out")])

    assert (tmp_path / "out" / "manifest.json").is_file()


def test_a_failed_build_leaves_the_existing_theme_untouched(tmp_path: Path) -> None:
    target = tmp_path / "original"
    target.mkdir()
    (target / "manifest.json").write_text("old")
    broken = tmp_path / "broken.zip"
    broken.write_text("not a zip")
    missing = tmp_path / "missing.zip"
    _write_zip(missing, {"sprites.png": _synthetic_sprites()})
    no_font_art = tmp_path / "nofont.zip"
    _write_zip(
        no_font_art, {"sprites.png": _synthetic_sprites(), "font.png": pygame.Surface((8, 8))}
    )

    for source, message in (
        (broken, "not a valid zip"),
        (missing, "no font.png"),
        (no_font_art, "expected at least"),
        (tmp_path / "absent.zip", "does not exist"),
    ):
        with pytest.raises(SystemExit, match=message):
            main([str(source), str(target)])
        assert (target / "manifest.json").read_text() == "old"
    assert [path.name for path in tmp_path.iterdir() if path.name.startswith(".")] == []

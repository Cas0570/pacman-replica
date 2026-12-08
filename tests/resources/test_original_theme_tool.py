"""Unit tests for the original-theme build helpers; no local theme or source art is read (D-055)."""

import pygame

from tools.make_original_theme import blank_unused, used_rects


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

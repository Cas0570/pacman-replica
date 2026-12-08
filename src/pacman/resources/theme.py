import json
from collections.abc import Mapping
from dataclasses import dataclass
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import PurePosixPath, PureWindowsPath
from types import MappingProxyType

import pygame

from pacman.resources.manifest import ThemeError, ThemeManifest

DEFAULT_THEME = "placeholder"
_THEME_PACKAGE = "pacman.assets.themes"
_MAZE_IMAGE = "maze.png"


class ThemeNotFoundError(ThemeError):
    """Report that the requested packaged theme folder does not exist."""


@dataclass(frozen=True, slots=True)
class Theme:
    """Provide the validated manifest and the theme's loaded assets."""

    manifest: ThemeManifest
    sprite_sheet: pygame.Surface
    font: pygame.Surface
    colors: Mapping[str, tuple[int, int, int]]
    sound_paths: Mapping[str, Traversable]
    sounds: Mapping[str, pygame.mixer.Sound]
    maze_image: pygame.Surface | None = None


class ThemeLoader:
    """Load themes from resources in the installed package."""

    @staticmethod
    def available() -> tuple[str, ...]:
        """Return the names of the theme folders that hold a manifest, sorted.

        Local gitignored themes (D-050) are listed only when present.
        """
        root: Traversable = files(_THEME_PACKAGE)
        return tuple(
            sorted(
                entry.name
                for entry in root.iterdir()
                if entry.is_dir() and entry.joinpath("manifest.json").is_file()
            )
        )

    @staticmethod
    def load(name: str) -> Theme:
        """Load a theme, decoding sounds only when the mixer is ready.

        A theme folder may hold an optional ``maze.png`` with transparent wall
        artwork that replaces the generated maze walls. Gitignored local themes
        (D-050) live in the same themes folder.
        """
        if (
            not name
            or name in {".", ".."}
            or PurePosixPath(name).name != name
            or PureWindowsPath(name).name != name
            or "\0" in name
        ):
            raise ThemeError([f"theme name must be a single folder name: {name!r}"])
        folder: Traversable = files(_THEME_PACKAGE).joinpath(name)
        if not folder.is_dir():
            raise ThemeNotFoundError([f"theme folder {name!r} was not found"])

        try:
            data = json.loads(folder.joinpath("manifest.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ThemeError([f"{name}/manifest.json: {exc}"]) from exc

        manifest = ThemeManifest.from_dict(data, folder)
        problems: list[str] = []
        sheet = _load_image(folder.joinpath(manifest.sprite_sheet.file), "sprite_sheet", problems)
        font = _load_image(folder.joinpath(manifest.font.file), "font", problems)
        maze_image: pygame.Surface | None = None
        if folder.joinpath(_MAZE_IMAGE).is_file():
            maze_image = _load_image(folder.joinpath(_MAZE_IMAGE), "maze_image", problems)
        colors = {key: _rgb(value) for key, value in manifest.colors.items()}
        sound_paths = {key: folder.joinpath(value) for key, value in manifest.sounds.items()}
        sounds: dict[str, pygame.mixer.Sound] = {}
        if pygame.mixer.get_init() is not None:
            for key, path in sound_paths.items():
                try:
                    with path.open("rb") as stream:
                        sounds[key] = pygame.mixer.Sound(file=stream)
                except (OSError, pygame.error) as exc:
                    problems.append(f"sounds.{key} ({path.name}): {exc}")
        if problems:
            raise ThemeError(problems)

        assert sheet is not None and font is not None
        return Theme(
            manifest,
            sheet,
            font,
            MappingProxyType(colors),
            MappingProxyType(sound_paths),
            MappingProxyType(sounds),
            maze_image,
        )


def _load_image(path: Traversable, label: str, problems: list[str]) -> pygame.Surface | None:
    try:
        with path.open("rb") as stream:
            return pygame.image.load(stream, path.name)
    except (OSError, pygame.error) as exc:
        problems.append(f"{label}.file ({path.name}): {exc}")
        return None


def _rgb(value: str) -> tuple[int, int, int]:
    color = pygame.Color(value)
    return color.r, color.g, color.b

"""Put the user's own arcade sound files into the local, gitignored ``original`` theme (T712).

Reads the numbered mp3 files from a folder (``01. Credit Sound.mp3`` ...), decodes
them with ``ffmpeg``, trims the leading and trailing silence, scales each clip to
the peak level of the placeholder sounds and writes ``<key>.wav`` into the theme
folder. A theme key whose file is missing keeps the placeholder sound already
there; nothing is synthesized. The output folder is gitignored (D-050, D-060) and
this script holds no audio data.

Usage: ``uv run python -m tools.make_original_sounds SOURCE_DIR [THEME_DIR]``
THEME_DIR defaults to ``src/pacman/assets/themes/original``. Needs ``ffmpeg`` on
the PATH. Run it after ``tools.make_original_theme``, which resets the sounds.
"""

import array
import shutil
import subprocess
import sys
import wave
from pathlib import Path

SAMPLE_RATE = 44100
_THRESHOLD = 100  # amplitude (of 32768) below which a sample counts as silence
_MIN_GAP = SAMPLE_RATE // 100  # a silent run of 10 ms separates two blips
TARGET_PEAK = 12000  # about -8.7 dB, the peak of the placeholder sounds
_DEFAULT_THEME = Path("src/pacman/assets/themes/original")

# Theme key -> (file number, which blip of the file). ``None`` keeps the whole clip.
SOURCE_MAP: dict[str, tuple[int, int | None]] = {
    "game_start": (2, None),
    "munch_a": (3, 0),
    "munch_b": (3, 1),
    "extra_life": (5, None),
    "siren_1": (6, None),
    "siren_2": (7, None),
    "siren_3": (8, None),
    "siren_4": (9, None),
    "siren_5": (10, None),
    "bonus_eaten": (11, None),
    "fright_loop": (12, None),
    "ghost_eaten": (13, None),
    "eyes_loop": (14, None),
    "death": (15, None),
}
UNUSED_FILES = (1, 4, 16)  # credit, corner munch, coffee break: no theme key
PLACEHOLDER_ONLY = ("energizer",)  # no matching file


class SoundBuildError(Exception):
    """Raised when a source file cannot be decoded."""


def trim(samples: array.array[int]) -> array.array[int]:
    """Drop the silence before the first and after the last audible sample."""
    loud = [i for i, value in enumerate(samples) if abs(value) >= _THRESHOLD]
    if not loud:
        return array.array("h")
    return samples[loud[0] : loud[-1] + 1]


def blips(samples: array.array[int]) -> list[array.array[int]]:
    """Split a clip into its audible runs, separated by 10 ms or more of silence."""
    runs: list[array.array[int]] = []
    start: int | None = None
    last_loud = 0
    for i, value in enumerate(samples):
        if abs(value) >= _THRESHOLD:
            if start is None:
                start = i
            last_loud = i
        elif start is not None and i - last_loud >= _MIN_GAP:
            runs.append(samples[start : last_loud + 1])
            start = None
    if start is not None:
        runs.append(samples[start : last_loud + 1])
    return runs


def normalize(samples: array.array[int], peak: int = TARGET_PEAK) -> array.array[int]:
    """Scale a clip so its largest sample is ``peak`` (the placeholder sounds peak at -8.7 dB)."""
    top = max((abs(value) for value in samples), default=0)
    if top == 0:
        return samples
    return array.array("h", (round(value * peak / top) for value in samples))


def decode(path: Path) -> array.array[int]:
    """Decode a file to mono 16-bit samples at ``SAMPLE_RATE`` with ffmpeg."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SoundBuildError("ffmpeg is not installed")
    command = [ffmpeg, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SAMPLE_RATE)]
    result = subprocess.run([*command, "-f", "s16le", "-"], capture_output=True, check=False)
    if result.returncode != 0:
        raise SoundBuildError(f"{path.name}: {result.stderr.decode(errors='replace').strip()}")
    samples = array.array("h")
    samples.frombytes(result.stdout[: len(result.stdout) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return samples


def write_wav(path: Path, samples: array.array[int]) -> None:
    """Write mono 16-bit samples as a WAV file."""
    data = array.array("h", samples)
    if sys.byteorder == "big":
        data.byteswap()
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes(data.tobytes())


def find_sources(folder: Path) -> dict[int, Path]:
    """Map the file number (the ``NN.`` prefix) to each mp3 in the folder."""
    found: dict[int, Path] = {}
    for path in sorted(folder.glob("*.mp3")):
        prefix = path.name.split(".", 1)[0].strip()
        if prefix.isdigit():
            found[int(prefix)] = path
    return found


def build_sounds(source: Path, theme: Path) -> list[str]:
    """Write the mapped sounds into ``theme``; return the keys that kept the placeholder."""
    if not theme.joinpath("manifest.json").is_file():
        raise SoundBuildError(f"{theme} is not a theme folder; build it first")
    sources = find_sources(source)
    staged: dict[str, array.array[int]] = {}
    kept: list[str] = []
    for key, (number, blip) in SOURCE_MAP.items():
        path = sources.get(number)
        if path is None:
            kept.append(key)
            continue
        clip = trim(decode(path))
        if blip is not None:
            parts = blips(clip)
            if len(parts) <= blip:
                raise SoundBuildError(f"{path.name}: expected at least {blip + 1} blips")
            clip = parts[blip]
        if len(clip) == 0:
            raise SoundBuildError(f"{path.name}: silent")
        staged[key] = normalize(clip)
    for key, samples in staged.items():
        write_wav(theme / f"{key}.wav", samples)
    return [*kept, *PLACEHOLDER_ONLY]


def main(argv: list[str]) -> None:
    """Convert the user's sound folder into the local theme."""
    if not argv:
        sys.exit(__doc__)
    theme = Path(argv[1]) if len(argv) > 1 else _DEFAULT_THEME
    try:
        kept = build_sounds(Path(argv[0]), theme)
    except (SoundBuildError, OSError) as exc:
        sys.exit(f"make_original_sounds: {exc}")
    sys.stdout.write(f"sounds written; placeholder kept for: {', '.join(kept) or 'none'}\n")


if __name__ == "__main__":
    main(sys.argv[1:])

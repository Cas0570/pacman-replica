"""Synthesize the placeholder theme's sounds with the standard library only."""

import math
import wave
from array import array
from collections.abc import Callable, Mapping
from pathlib import Path

SAMPLE_RATE = 22_050
SAMPLE_WIDTH = 2
SOUND_KEYS = (
    "munch_a",
    "munch_b",
    "energizer",
    "fright_loop",
    "eyes_loop",
    "siren_1",
    "siren_2",
    "siren_3",
    "siren_4",
    "siren_5",
    "ghost_eaten",
    "bonus_eaten",
    "extra_life",
    "death",
    "game_start",
)
_THEME_DIR = Path(__file__).resolve().parents[1] / "src/pacman/assets/themes/placeholder"
_PEAK = 12_000
_TAU = 2 * math.pi


def _count(seconds: float) -> int:
    return round(seconds * SAMPLE_RATE)


def _square(phase: float) -> float:
    return 1.0 if math.sin(phase) >= 0 else -1.0


def _envelope(i: int, n: int, fade: int = 200) -> float:
    return min(1.0, i / fade, (n - 1 - i) / fade)


def _notes(
    notes: list[tuple[float, float]], wave_fn: Callable[[float], float], decay: float = 0.0
) -> list[float]:
    """Render (frequency, seconds) notes; frequency 0 is a rest."""
    out: list[float] = []
    for freq, seconds in notes:
        n = _count(seconds)
        for i in range(n):
            amp = 0.0 if freq == 0 else wave_fn(_TAU * freq * i / SAMPLE_RATE)
            out.append(amp * _envelope(i, n) * (1.0 - decay * i / n))
    return out


def _sweep(f0: float, f1: float, seconds: float, wave_fn: Callable[[float], float]) -> list[float]:
    n = _count(seconds)
    phase = 0.0
    out: list[float] = []
    for i in range(n):
        phase += _TAU * (f0 + (f1 - f0) * i / n) / SAMPLE_RATE
        out.append(wave_fn(phase) * _envelope(i, n) * (1.0 - i / n))
    return out


def _loop(base: float, depth: float, mod_cycles: int, seconds: float) -> list[float]:
    """A tone warbling by `depth` Hz, `mod_cycles` times per loop.

    The base pitch is snapped to a whole number of cycles per loop and the
    modulation is periodic, so the last sample flows into the first one.
    """
    n = _count(seconds)
    cycles = max(1, round(base * n / SAMPLE_RATE))
    index = depth * n / SAMPLE_RATE / mod_cycles  # modulation index in radians
    return [
        math.sin(_TAU * cycles * i / n + index * math.sin(_TAU * mod_cycles * i / n))
        for i in range(n)
    ]


def _sounds() -> dict[str, list[float]]:
    sine = math.sin
    return {
        "munch_a": _notes([(440.0, 0.04), (330.0, 0.05)], _square),
        "munch_b": _notes([(330.0, 0.04), (440.0, 0.05)], _square),
        "energizer": _sweep(300.0, 900.0, 0.25, _square),
        "fright_loop": _loop(220.0, 60.0, 8, 0.4),
        "eyes_loop": _loop(700.0, 250.0, 4, 0.4),
        "siren_1": _loop(300.0, 80.0, 2, 0.5),
        "siren_2": _loop(340.0, 90.0, 2, 0.5),
        "siren_3": _loop(380.0, 100.0, 2, 0.5),
        "siren_4": _loop(430.0, 110.0, 2, 0.5),
        "siren_5": _loop(490.0, 120.0, 2, 0.5),
        "ghost_eaten": _sweep(200.0, 1600.0, 0.4, _square),
        "bonus_eaten": _notes([(660.0, 0.08), (880.0, 0.08), (1320.0, 0.16)], sine),
        "extra_life": _notes(
            [(523.0, 0.1), (659.0, 0.1), (784.0, 0.1), (1047.0, 0.1), (784.0, 0.1), (1047.0, 0.3)],
            _square,
        ),
        "death": _sweep(900.0, 80.0, 1.4, _square),
        "game_start": _notes(
            [
                (392.0, 0.2),
                (523.0, 0.2),
                (659.0, 0.2),
                (784.0, 0.4),
                (0.0, 0.1),
                (659.0, 0.2),
                (784.0, 0.8),
            ],
            _square,
        ),
    }


def _encode(samples: list[float]) -> bytes:
    data = array("h", (round(max(-1.0, min(1.0, s)) * _PEAK) for s in samples))
    if data.itemsize != SAMPLE_WIDTH:  # pragma: no cover - platform guard
        raise RuntimeError("array 'h' must be 16-bit")
    if _is_big_endian():  # pragma: no cover - platform guard
        data.byteswap()
    return data.tobytes()


def _is_big_endian() -> bool:
    return array("h", [1]).tobytes()[0] == 0


def render() -> Mapping[str, bytes]:
    """Return every sound key mapped to its 16-bit mono PCM frames."""
    return {key: _encode(samples) for key, samples in _sounds().items()}


def write_sounds(folder: Path) -> None:
    """Write one `<key>.wav` per sound key into `folder`."""
    folder.mkdir(parents=True, exist_ok=True)
    for key, frames in render().items():
        with wave.open(str(folder / f"{key}.wav"), "wb") as sound:
            sound.setparams((1, SAMPLE_WIDTH, SAMPLE_RATE, 0, "NONE", "not compressed"))
            sound.writeframes(frames)


def main() -> None:
    write_sounds(_THEME_DIR)


if __name__ == "__main__":
    main()

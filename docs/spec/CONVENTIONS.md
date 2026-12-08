# CONVENTIONS — how code is written here

## 1 Language and tooling

- Python ≥ 3.12, fully type-hinted, `mypy --strict` clean. No `Any` unless a
  third-party API forces it (comment why).
- `ruff format` formatting, `ruff check` lint (config in `pyproject.toml`).
- Dependencies through `uv` only (`uv add`, `uv add --dev`). Adding a
  runtime dependency needs a DECISIONS entry.
- Quality gate: `uv run python tools/check.py` must pass before a task is
  handed over for review.

## 2 OOP rules

### 2.1 Abstraction

- Base classes that must not be instantiated inherit from `abc.ABC` and mark
  the required hooks with `@abstractmethod`.
- Boundaries between layers that only need "something that can do X" use
  `typing.Protocol` (e.g. a `SoundPlayer` the audio code calls), so tests can
  pass fakes.

### 2.2 Inheritance

- Inherit only for a real "is-a" with shared behaviour (Actor → Player/Ghost,
  Ghost → personalities, GhostState → states, Scene → scenes).
- Keep hierarchies shallow: at most 2 concrete levels under an ABC.
- Subclasses extend through the hooks the base class defines (template
  method). Don't override a public method just to change one step.
- Prefer composition for capabilities (a `Ghost` *has* a state, an `Animation`
  *has* frames).

### 2.3 Encapsulation (private and public)

- State is private by default: `self._position`. Expose it read-only with
  `@property`. Change it only through methods that keep the object valid
  (`player.set_desired(direction)`, not `player._desired = ...` from outside).
- Use name-mangled `self.__x` only when a subclass must never touch a
  base-class attribute (e.g. `Actor.__accumulator`). Rare, deliberate.
- No code reaches into another object's `_private` attributes, tests included.
  If a test needs it, add a public read-only property or a factory.
- Module-private helpers start with `_`. `__all__` is not needed.

### 2.4 Polymorphism

- No type-switching (`isinstance` chains, `if ghost_id == ...`) for
  behaviour; put the behaviour on the class. `match` on enums is fine for
  pure data mapping (e.g. enum → animation key).

### 2.5 Value objects and data

- Immutable values: `@dataclass(frozen=True, slots=True)` (positions, level
  specs, events, manifest entries).
- Closed sets: `enum.Enum` (`Direction`, `TileType`, `GhostId`, `BonusKind`).
- No magic numbers in game code: gameplay values come from
  `config/constants.py`, `domain/levels.py` or `data/`. Each constant
  that comes from MECHANICS has a comment with the section.

## 3 Naming and size

- `PascalCase` classes, `snake_case` functions/variables/modules,
  `UPPER_SNAKE` constants, `_leading_underscore` private.
- Booleans read as questions: `is_frightened`, `can_use_door`, `has_pellet`.
- Ticks are named as ticks (`duration_ticks`), percentages as `_pct`, pixels
  as `_px` when a name could be ambiguous.
- One main public class per module. Modules ≲ 300 lines, functions ≲ 40
  lines. Split before they grow past that.

## 4 Docstrings and comments

- Google-style docstrings on every public module function, class and method
  (enforced by ruff `D`). First line says what it does, not how.
- Comments explain *why* (a rule, a source, a trade-off), not what the code does.
- Cite the spec where a rule comes from: `# MECHANICS 5.2 tie-break order`.

## 5 Tests

- pytest, files `tests/<package>/test_<module>.py`, functions
  `test_<behaviour>()`, typed `-> None`.
- Arrange / act / assert, one behaviour per test, no logic loops that hide
  which case failed (use `@pytest.mark.parametrize`).
- Domain tests: no pygame, small mazes from `Maze.from_rows`, explicit tick
  counts, seeded `GameRng`.
- Every MECHANICS rule touched by a task gets a test that cites the section.
- Bug fixes start with a failing test that reproduces the bug.

## 6 Git

- The user reviews and commits. Claude does not commit, push or rewrite history.
- At the end of a task, propose a Conventional Commit message:
  `feat(domain): add ghost house release rules (T406)`.
- Never commit generated caches, `.venv`, or user data (`.gitignore`).

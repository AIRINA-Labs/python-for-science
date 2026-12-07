"""Passe 3.3 — Python 3.10+ features.

Comble les lacunes "Python 3.10+" identifiees en §2.3 de AUDIT.md en
inserant 5 nouvelles sections pedagogiques :

- L06 (pos avant key-takeaways) : match/case + walrus :=
- L07 (pos avant key-takeaways) : type hints modernes (|, list[int], Self)
- L08 (pos avant key-takeaways) : @functools.cache + perf_counter + RecursionError
- L09 (pos avant transition-bridge) : breakpoint() + raise from + ExceptionGroup
- L13 (pos avant key-takeaways) : @dataclass(slots/frozen/kw_only) + Self + Protocol + abc.ABC

Idempotent via sentinel `passe-3-3-v1`.
"""
from __future__ import annotations
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell
import sys
import io
import uuid
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-3-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def md_cell(source: str):
    c = new_markdown_cell(source=source)
    c["id"] = uuid.uuid4().hex[:12]
    return c


def code_cell(source: str):
    c = new_code_cell(source=source)
    c["id"] = uuid.uuid4().hex[:12]
    return c


def find_key_takeaways_pos(nb) -> int:
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        if '<a id="key-takeaways">' in s:
            return i
    return -1


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


# ---------------- L06 : match/case + walrus ---------------- #

L06_CELLS = [
    md_cell(
        '## Structural pattern matching — `match/case` (Python 3.10+)\n\n'
        'Python 3.10 introduced `match/case`, a powerful dispatch construct. '
        'It is **not** a `switch` statement — it matches on **structure**, not just equality.\n'
    ),
    code_cell(
        "def classify(point):\n"
        "    match point:\n"
        "        case (0, 0):\n"
        '            return "origin"\n'
        "        case (0, y):\n"
        '            return f"on Y axis at y={y}"\n'
        "        case (x, 0):\n"
        '            return f"on X axis at x={x}"\n'
        "        case (x, y) if x == y:\n"
        '            return f"on diagonal at {x}"\n'
        "        case (x, y):\n"
        '            return f"generic ({x}, {y})"\n'
        "        case _:\n"
        '            return "not a 2D point"\n'
        "\n"
        "for p in [(0, 0), (0, 5), (3, 0), (4, 4), (2, 7), [1, 2, 3]]:\n"
        "    print(p, '→', classify(p))\n"
    ),
    md_cell(
        'Key features:\n\n'
        '- **Capture variables** : `case (x, y)` binds `x` and `y` to the values\n'
        '- **Guard clauses** : `case (x, y) if x == y` adds a boolean condition\n'
        '- **Wildcard** `_` : catch-all (always matches)\n'
        '- **Class patterns** : `case Point(x=0, y=y)` destructures by attribute (works on dataclasses)\n'
        '- **OR patterns** : `case 1 | 2 | 3` matches any of the values\n\n'
        'Use `match/case` when you dispatch on structure (shapes, tagged unions, AST walks). '
        'For plain value equality with 2-3 branches, `if/elif` is still clearer.\n'
    ),
    md_cell(
        '## The walrus operator `:=` (Python 3.8+)\n\n'
        'The **assignment expression** `:=` lets you assign a value **and** use it in the same expression. '
        'Most useful in `while` loops and comprehensions.\n'
    ),
    code_cell(
        "# Without walrus : compute, assign, test — 3 statements\n"
        "data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]\n"
        "squared = [x * x for x in data]\n"
        "filtered = [s for s in squared if s > 20]\n"
        "print('without walrus:', filtered)\n"
        "\n"
        "# With walrus : compute-and-filter in one pass\n"
        "filtered = [s for x in data if (s := x * x) > 20]\n"
        "print('with walrus:   ', filtered)\n"
        "\n"
        "# Canonical read-until-empty loop\n"
        "lines = iter(['first', 'second', 'third', ''])\n"
        "while (line := next(lines, '')):\n"
        "    print('got:', line)\n"
    ),
]


# ---------------- L07 : modern type hints ---------------- #

L07_CELLS = [
    md_cell(
        '## Modern type annotations (Python 3.10+)\n\n'
        'Python 3.9+ lets you write generic containers natively (`list[int]`, `dict[str, float]`), '
        'and Python 3.10+ adds the `|` syntax for union types. '
        'Prefer these over `typing.List`, `typing.Dict`, `typing.Union`, `typing.Optional`.\n'
    ),
    code_cell(
        "from math import pi, sqrt\n"
        "\n"
        "def surface_volume_sphere(radius: float) -> tuple[float, float]:\n"
        '    """Surface area and volume of a sphere of given radius."""\n'
        "    surface = 4 * pi * radius ** 2\n"
        "    volume = 4 / 3 * pi * radius ** 3\n"
        "    return surface, volume\n"
        "\n"
        "def find_user(user_id: int, users: dict[int, str]) -> str | None:\n"
        '    """Return the user name, or None if absent."""\n'
        "    return users.get(user_id)\n"
        "\n"
        "def norm(vec: list[float]) -> float:\n"
        '    """Euclidean norm of a vector."""\n'
        "    return sqrt(sum(x * x for x in vec))\n"
        "\n"
        "print(surface_volume_sphere(1.0))\n"
        "print(find_user(1, {1: 'Ada', 2: 'Linus'}))\n"
        "print(find_user(99, {1: 'Ada'}))\n"
        "print(norm([3.0, 4.0]))\n"
    ),
    md_cell(
        'Reading guide:\n\n'
        '- `tuple[float, float]` — fixed-length 2-tuple of floats (vs `tuple[float, ...]` for variable length)\n'
        '- `dict[int, str]` — dict mapping int keys to str values (Python 3.9+, replaces `typing.Dict`)\n'
        '- `str | None` — either a string or None (Python 3.10+, replaces `Optional[str]`)\n'
        '- `list[float]` — list of floats (replaces `typing.List[float]`)\n\n'
        'Type hints are **not** enforced at runtime. Use `mypy`, `pyright`, or `ruff check` to catch violations. '
        'In scientific code, annotate public functions at module boundaries; internal helpers may be left unannotated.\n'
    ),
]


# ---------------- L08 : functools.cache + perf_counter ---------------- #

L08_CELLS = [
    md_cell(
        '## Memoization done right — `@functools.cache` (Python 3.9+)\n\n'
        '`@functools.cache` is the modern name for `@functools.lru_cache(maxsize=None)` — '
        'an unbounded memoization decorator that trades memory for repeated compute. '
        'It turns exponential recursive Fibonacci into linear.\n'
    ),
    code_cell(
        "from functools import cache\n"
        "from time import perf_counter\n"
        "\n"
        "def fib_naive(n: int) -> int:\n"
        "    if n < 2:\n"
        "        return n\n"
        "    return fib_naive(n - 1) + fib_naive(n - 2)\n"
        "\n"
        "@cache\n"
        "def fib_cached(n: int) -> int:\n"
        "    if n < 2:\n"
        "        return n\n"
        "    return fib_cached(n - 1) + fib_cached(n - 2)\n"
        "\n"
        "# Time both on n=32 (small enough that the naive one finishes)\n"
        "t0 = perf_counter()\n"
        "fib_naive(32)\n"
        "t_naive = perf_counter() - t0\n"
        "\n"
        "t0 = perf_counter()\n"
        "fib_cached(32)\n"
        "t_cached = perf_counter() - t0\n"
        "\n"
        "print(f'naive   fib(32) : {t_naive * 1000:.2f} ms')\n"
        "print(f'cached  fib(32) : {t_cached * 1000:.4f} ms')\n"
        "print(f'speedup         : {t_naive / max(t_cached, 1e-9):,.0f}x')\n"
        "print(f'cache info      : {fib_cached.cache_info()}')\n"
    ),
    md_cell(
        'Use `perf_counter` (Python 3.3+) for wall-clock benchmarks — monotonic and higher-resolution than `time.time()`. '
        'For statistical timing in Jupyter, prefer `%timeit`.\n\n'
        'Caveats :\n\n'
        '- Arguments must be **hashable**. Lists and dicts raise `TypeError`\n'
        '- Cache lives for the lifetime of the function object. Use `fn.cache_clear()` to reset\n'
        '- For bounded memory use `@functools.lru_cache(maxsize=1024)` instead of `@cache`\n'
        '- Recursion still bounded : `sys.getrecursionlimit()` applies\n'
    ),
    code_cell(
        "import sys\n"
        "\n"
        "@cache\n"
        "def fact(n: int) -> int:\n"
        "    return 1 if n == 0 else n * fact(n - 1)\n"
        "\n"
        "print('recursion limit :', sys.getrecursionlimit())\n"
        "try:\n"
        "    fact(2000)\n"
        "except RecursionError as e:\n"
        "    print('RecursionError  :', e)\n"
        "\n"
        "# Fix : raise the limit (use with care — stack overflow is a hard crash)\n"
        "sys.setrecursionlimit(3000)\n"
        "print('fact(2000) OK   :', len(str(fact(2000))), 'digits')\n"
    ),
]


# ---------------- L09 : breakpoint + raise from + ExceptionGroup ---------------- #

L09_CELLS = [
    md_cell(
        '## `breakpoint()` — the modern way to debug (Python 3.7+)\n\n'
        'Drop `breakpoint()` anywhere in your code. It calls the configured debugger — `pdb` by default, '
        'or whatever `PYTHONBREAKPOINT` points to (`ipdb`, `pudb`, VS Code remote). '
        'This replaces the old `import pdb; pdb.set_trace()` boilerplate.\n'
    ),
    code_cell(
        "# Example (not run here — would open an interactive debugger)\n"
        "# def divide(a, b):\n"
        "#     breakpoint()      # inspect a, b, step through, 'c' to continue\n"
        "#     return a / b\n"
        "# divide(10, 0)\n"
        "\n"
        "# To disable all breakpoints without editing code :\n"
        "#   export PYTHONBREAKPOINT=0\n"
        "# To route to a different debugger :\n"
        "#   export PYTHONBREAKPOINT=ipdb.set_trace\n"
        "\n"
        "# Jupyter equivalents still work and are often more ergonomic in notebooks :\n"
        "#   %debug         # post-mortem on the last exception\n"
        "#   %pdb on        # auto-drop into pdb on every uncaught exception\n"
        "print('breakpoint() + %debug + %pdb cover 95% of interactive debugging needs')\n"
    ),
    md_cell(
        '## Exception chaining — `raise ... from ...`\n\n'
        'When you catch one exception and raise another, chain them with `raise NewError(...) from original`. '
        'This preserves the original traceback and makes the real cause visible.\n'
    ),
    code_cell(
        "class ConfigError(Exception):\n"
        "    pass\n"
        "\n"
        "def load_port(config: dict) -> int:\n"
        "    try:\n"
        '        return int(config["port"])\n'
        "    except KeyError as e:\n"
        '        raise ConfigError("missing required key \'port\'") from e\n'
        "    except ValueError as e:\n"
        '        raise ConfigError(f"port must be an integer, got {config[\'port\']!r}") from e\n'
        "\n"
        "try:\n"
        '    load_port({"host": "localhost"})\n'
        "except ConfigError as err:\n"
        "    print(f'{type(err).__name__}: {err}')\n"
        "    print(f'caused by      : {type(err.__cause__).__name__}: {err.__cause__}')\n"
        "\n"
        "try:\n"
        '    load_port({"port": "not-a-number"})\n'
        "except ConfigError as err:\n"
        "    print(f'{type(err).__name__}: {err}')\n"
        "    print(f'caused by      : {type(err.__cause__).__name__}: {err.__cause__}')\n"
    ),
    md_cell(
        '## `ExceptionGroup` and `except*` (Python 3.11+)\n\n'
        'When several independent operations may each fail — parallel tasks, batch processing, '
        'multi-source retrievals — you can collect their exceptions into an `ExceptionGroup` '
        'and handle them collectively with `except*`. Essential for `asyncio.TaskGroup` '
        '(Python 3.11+) which raises an `ExceptionGroup` when multiple tasks fail.\n'
        '\n'
        '```python\n'
        'try:\n'
        '    async with asyncio.TaskGroup() as tg:\n'
        '        tg.create_task(fetch_a())\n'
        '        tg.create_task(fetch_b())\n'
        '        tg.create_task(fetch_c())\n'
        'except* ConnectionError as eg:\n'
        '    log.warning("some fetches failed: %s", eg.exceptions)\n'
        'except* ValueError as eg:\n'
        '    log.error("bad data from upstream: %s", eg.exceptions)\n'
        '```\n'
        '\n'
        'Asynchronous programming is covered in L17.\n'
    ),
]


# ---------------- L13 : modern dataclass + Self + Protocol + ABC ---------------- #

L13_CELLS = [
    md_cell(
        '## Modern dataclasses — `slots`, `frozen`, `kw_only` (Python 3.10+)\n\n'
        '`@dataclass` eliminates `__init__` / `__repr__` / `__eq__` boilerplate. '
        'The modern knobs — `slots=True` (faster attribute access, lower memory), '
        '`frozen=True` (immutable, hashable), `kw_only=True` (no positional args, prevents '
        'argument-order bugs) — should be your default for value-type classes.\n'
    ),
    code_cell(
        "from dataclasses import dataclass\n"
        "from math import sqrt\n"
        "from typing import Self\n"
        "\n"
        "@dataclass(slots=True, frozen=True, kw_only=True)\n"
        "class Point:\n"
        "    x: float\n"
        "    y: float\n"
        "\n"
        "    def __abs__(self) -> float:\n"
        "        return sqrt(self.x ** 2 + self.y ** 2)\n"
        "\n"
        "    @classmethod\n"
        "    def from_polar(cls, r: float, theta: float) -> Self:\n"
        '        """Construct from polar coordinates. `Self` = Point here, Point3D in a subclass."""\n'
        "        from math import cos, sin\n"
        "        return cls(x=r * cos(theta), y=r * sin(theta))\n"
        "\n"
        "p = Point(x=3.0, y=4.0)\n"
        "print(p)\n"
        "print('|p| =', abs(p))\n"
        "print('from polar :', Point.from_polar(1.0, 0.0))\n"
        "\n"
        "# frozen=True → hashable → usable as dict keys / set members\n"
        "cache = {p: 'origin-ish'}\n"
        "print('hashable OK:', cache[Point(x=3.0, y=4.0)])\n"
        "\n"
        "# frozen=True → mutation raises\n"
        "try:\n"
        "    p.x = 10\n"
        "except AttributeError as e:\n"
        "    print('frozen     :', e)\n"
    ),
    md_cell(
        'When to use which flag :\n\n'
        '- `slots=True` : almost always — 20-40% memory savings and faster attribute access\n'
        '- `frozen=True` : when the value is semantically a value (coordinates, intervals, config). Required to use as dict keys\n'
        '- `kw_only=True` : when positional args would be ambiguous (3+ fields of same type, or defaults)\n'
        '- `typing.Self` (3.11+) : the right return type for `classmethod` constructors — propagates to subclasses automatically\n'
    ),
    md_cell(
        '## Abstract bases — `abc.ABC` and `typing.Protocol`\n\n'
        'When you want to declare an interface, you have two tools, each for a different use case :\n\n'
        '**`abc.ABC` + `@abstractmethod`** — **nominal subtyping** (explicit inheritance).\n'
        'Prevents instantiation of incomplete subclasses at object-construction time.\n'
        '\n'
        '**`typing.Protocol`** — **structural subtyping** (duck typing with teeth).\n'
        'A class matches a Protocol if it has the right methods, no inheritance required. '
        'Checked by the type checker, not at runtime.\n'
    ),
    code_cell(
        "from abc import ABC, abstractmethod\n"
        "from typing import Protocol\n"
        "\n"
        "# --- Nominal : abc.ABC ---\n"
        "class Shape(ABC):\n"
        "    @abstractmethod\n"
        "    def area(self) -> float: ...\n"
        "\n"
        "    @abstractmethod\n"
        "    def perimeter(self) -> float: ...\n"
        "\n"
        "class Rectangle(Shape):\n"
        "    def __init__(self, w: float, h: float) -> None:\n"
        "        self.w, self.h = w, h\n"
        "    def area(self) -> float:\n"
        "        return self.w * self.h\n"
        "    def perimeter(self) -> float:\n"
        "        return 2 * (self.w + self.h)\n"
        "\n"
        "try:\n"
        "    Shape()                           # fails at construction time\n"
        "except TypeError as e:\n"
        "    print('abstract :', e)\n"
        "\n"
        "r = Rectangle(3.0, 4.0)\n"
        "print('area     :', r.area())\n"
        "\n"
        "# --- Structural : Protocol ---\n"
        "class SupportsArea(Protocol):\n"
        "    def area(self) -> float: ...\n"
        "\n"
        "def total_area(shapes: list[SupportsArea]) -> float:\n"
        "    return sum(s.area() for s in shapes)\n"
        "\n"
        "class Circle:                         # no inheritance from SupportsArea\n"
        "    def __init__(self, r: float) -> None:\n"
        "        self.r = r\n"
        "    def area(self) -> float:\n"
        "        return 3.14159 * self.r ** 2\n"
        "\n"
        "print('total    :', total_area([Rectangle(2, 3), Circle(1.0)]))\n"
    ),
    md_cell(
        'Choose nominal (`ABC`) when the hierarchy is designed and closed (your codebase, your framework). '
        'Choose structural (`Protocol`) when you want third-party types to satisfy your interface without '
        'inheriting from it — this is the Python version of Go interfaces, and the right choice for most '
        'library API surfaces.\n'
    ),
]


# ---------------- Application ---------------- #

def apply_section(nb_path: Path, cells: list, label: str, anchor_finder) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    pos = anchor_finder(nb)
    if pos < 0:
        return [f"{label}: anchor not found, SKIPPED"]

    for i, nc in enumerate(cells):
        nb.cells.insert(pos + i, nc)
    changes.append(f"{label}: inserted {len(cells)} cells at pos {pos}")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def l09_anchor(nb) -> int:
    """L09 : insert before the FINAL learn-block (just before the transition-bridge
    at the end of the notebook). There are two learn-block markers in L09 —
    an early one around cell 9 and the real end-of-notebook one around cell 61.
    Target the end marker via `batch1:bridge-09` and insert just before the
    preceding learn-block / transition-bridge pair."""
    bridge_idx = -1
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        if "batch1:bridge-09" in s:
            bridge_idx = i
            break
    if bridge_idx < 0:
        return -1
    # Walk back past the transition-bridge and learn-block markers (2-3 cells)
    target = bridge_idx
    for j in range(bridge_idx - 1, max(bridge_idx - 4, -1), -1):
        s = cell_src(nb.cells[j])
        if "transition-bridge" in s or "learn-block" in s:
            target = j
    return target


def main() -> int:
    report = {}
    report["L06 match/case + walrus"] = apply_section(
        ROOT / "lectures" / "06-flow-control.ipynb",
        L06_CELLS, "L06", find_key_takeaways_pos,
    )
    report["L07 modern type hints"] = apply_section(
        ROOT / "lectures" / "07-functions.ipynb",
        L07_CELLS, "L07", find_key_takeaways_pos,
    )
    report["L08 functools.cache + perf_counter"] = apply_section(
        ROOT / "lectures" / "08-recursion-lambda.ipynb",
        L08_CELLS, "L08", find_key_takeaways_pos,
    )
    report["L09 breakpoint + raise from + ExceptionGroup"] = apply_section(
        ROOT / "lectures" / "09-errors-debugging.ipynb",
        L09_CELLS, "L09", l09_anchor,
    )
    report["L13 modern dataclass + Self + Protocol + abc"] = apply_section(
        ROOT / "lectures" / "13-oop.ipynb",
        L13_CELLS, "L13", find_key_takeaways_pos,
    )

    print("Passe 3.3 - Python 3.10+ features report")
    print("=" * 60)
    total = 0
    for section, changes in report.items():
        print(f"\n{section}:")
        for c in changes:
            print(f"  {c}")
            if c.startswith(("L0", "L1")) and "inserted" in c:
                # pull the count
                total += int(c.split("inserted ")[1].split(" cells")[0])
    print(f"\n{'=' * 60}\nTotal cells inserted: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

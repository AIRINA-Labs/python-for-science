"""Passe 3.4bis — pytest + doctest en L09.

Nouvelle section 'Test what you write — pytest and doctest' inseree
juste apres la section ExceptionGroup de L09 (apres Passe 3.3), avant
le learn-block de fin de notebook.

Comble l'omission 'pytest' listee en 2.3 d'AUDIT.md : L09 enseigne
errors + debugging, la suite logique est tests unitaires.

Idempotent via sentinel `passe-pytest-v1`.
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

SENTINEL = "passe-pytest-v1"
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


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


def find_insertion_pos(nb) -> int:
    """Insert just before the final learn-block (end-of-notebook marker).
    Walk forward to find bridge-09 marker, then back up to just before
    the learn-block or transition-bridge that precedes it."""
    bridge_idx = -1
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        if "batch1:bridge-09" in s:
            bridge_idx = i
            break
    if bridge_idx < 0:
        return -1
    target = bridge_idx
    for j in range(bridge_idx - 1, max(bridge_idx - 4, -1), -1):
        s = cell_src(nb.cells[j])
        if "transition-bridge" in s or "learn-block" in s:
            target = j
    return target


L09_PYTEST_CELLS = [
    md_cell(
        '## Test what you write — `pytest` and `doctest`\n\n'
        'Debugging catches errors after they bite you. Tests catch them **before**. '
        'Two stdlib-and-ecosystem tools cover 95 % of what a scientist needs : '
        '`pytest` for test files living alongside code, and `doctest` for executable examples '
        'embedded in docstrings. Neither is scary — both are mostly plain Python with an '
        '`assert`.\n'
    ),
    md_cell(
        '### `pytest` — the standard test runner\n\n'
        '`pytest` discovers and runs tests automatically. The discovery rules are three naming '
        'conventions you memorize once : test files are `test_*.py` (or `*_test.py`), test functions '
        'are `test_*`, test classes are `Test*`. Everything else is plain Python with `assert`.\n'
    ),
    code_cell(
        "def is_prime(n: int) -> bool:\n"
        '    """Return True iff n is a prime integer (n >= 2)."""\n'
        "    if n < 2:\n"
        "        return False\n"
        "    if n < 4:\n"
        "        return True\n"
        "    if n % 2 == 0:\n"
        "        return False\n"
        "    i = 3\n"
        "    while i * i <= n:\n"
        "        if n % i == 0:\n"
        "            return False\n"
        "        i += 2\n"
        "    return True\n"
        "\n"
        "# In a real project this lives in test_primes.py, next to primes.py.\n"
        "# Run from the shell with :  pytest test_primes.py -v\n"
        "def test_is_prime_small_cases() -> None:\n"
        "    assert not is_prime(0)\n"
        "    assert not is_prime(1)\n"
        "    assert is_prime(2)\n"
        "    assert is_prime(3)\n"
        "    assert not is_prime(4)\n"
        "\n"
        "def test_is_prime_known_values() -> None:\n"
        "    primes = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31}\n"
        "    for n in range(2, 32):\n"
        "        assert is_prime(n) == (n in primes), f'wrong classification for {n}'\n"
        "\n"
        "def test_is_prime_negatives() -> None:\n"
        "    for n in [-1, -7, -100]:\n"
        "        assert not is_prime(n)\n"
        "\n"
        "# Here in the notebook we call the tests directly ; pytest would discover them automatically.\n"
        "for fn in [test_is_prime_small_cases, test_is_prime_known_values, test_is_prime_negatives]:\n"
        "    fn()\n"
        "    print(f'{fn.__name__} PASSED')\n"
    ),
    md_cell(
        'Four idioms that cover most pytest work :\n\n'
        '- **Plain `assert`** — pytest rewrites `assert` statements to give you rich failure messages '
        '(no need for `self.assertEqual` boilerplate like in `unittest`)\n'
        '- **`pytest.raises`** — `with pytest.raises(ValueError): bad_call()` tests that an exception is '
        'raised\n'
        '- **Parametrization** — `@pytest.mark.parametrize("n,expected", [(2, True), (4, False), ...])` '
        'generates one test per case\n'
        '- **Fixtures** — `@pytest.fixture` injects setup state (temp dirs via `tmp_path`, mock HTTP, '
        'database handles)\n\n'
        'Install with `pip install pytest` or `uv add --dev pytest`. Run `pytest -v` from the project root ; '
        'it will discover and run every `test_*.py` under the tree.\n'
    ),
    md_cell(
        '### `doctest` — executable examples in docstrings\n\n'
        '`doctest` runs the `>>>` lines in your docstrings as tests. Zero infrastructure, zero test '
        'files. Perfect for small pure functions where the usage example *is* the test. The '
        'docstring stays readable, the examples are verified to be in sync with the code.\n'
    ),
    code_cell(
        "def factorial(n: int) -> int:\n"
        "    '''Return n factorial.\n"
        "\n"
        "    >>> factorial(0)\n"
        "    1\n"
        "    >>> factorial(5)\n"
        "    120\n"
        "    >>> factorial(10)\n"
        "    3628800\n"
        "    >>> factorial(-1)\n"
        "    Traceback (most recent call last):\n"
        "        ...\n"
        "    ValueError: factorial is not defined for negative integers\n"
        "    '''\n"
        "    if n < 0:\n"
        "        raise ValueError('factorial is not defined for negative integers')\n"
        "    result = 1\n"
        "    for i in range(2, n + 1):\n"
        "        result *= i\n"
        "    return result\n"
        "\n"
        "# Run the embedded tests\n"
        "import doctest\n"
        "results = doctest.testmod(verbose=False)\n"
        "print(f'doctest : {results.attempted} examples, {results.failed} failures')\n"
    ),
    md_cell(
        'Choose which to use when :\n\n'
        '- **`doctest`** when the example *is* the documentation — tiny pure functions, teaching code, '
        'library tutorials. Stays in the docstring, readers see it, pytest can also pick it up via '
        '`--doctest-modules`\n'
        '- **`pytest`** for everything else — integration, parametrized scans, fixture-heavy setup, '
        'anything that would bloat the docstring\n\n'
        'For scientific code, the useful pairing is : **doctest on helper math functions** (the examples '
        'double as spec), **pytest with `pytest.approx` on numerical pipelines** (floating-point tolerance '
        'built in), **pytest with `tmp_path` for I/O code** (clean per-test working directories).\n'
    ),
]


def main() -> int:
    nb_path = ROOT / "lectures" / "09-errors-debugging.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        print("L09 pytest: unchanged")
        return 0
    pos = find_insertion_pos(nb)
    if pos < 0:
        print("L09: bridge-09 anchor not found, SKIPPED")
        return 1
    for i, nc in enumerate(L09_PYTEST_CELLS):
        nb.cells.insert(pos + i, nc)
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    print(f"L09 pytest: inserted {len(L09_PYTEST_CELLS)} cells at pos {pos}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

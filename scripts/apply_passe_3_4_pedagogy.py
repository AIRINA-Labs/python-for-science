"""Passe 3.4 — Pédagogie manquante.

Inserts new pedagogical content into notebooks. Idempotent via sentinel
`passe-3-4-v1`. All inserts use UUID-based cell ids per nbformat v4.

Covers :
- L02 : new IEEE 754 section before the coercion transition-bridge
  (0.1 + 0.2 != 0.3 + math.isclose). Critical for STEM audience.
- L07 : mutable default argument pitfall (new section)
- L07 : LEGB + nonlocal (new section)
- C1 : lesson mapping banner at the top
- C2 : lesson mapping banner at the top
- algorithms-bonus : complexity table appendix at the end
"""
from __future__ import annotations
import nbformat
import uuid
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-4-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


def md_cell(source: str) -> nbformat.NotebookNode:
    cell = nbformat.v4.new_markdown_cell(source=source)
    cell["id"] = uuid.uuid4().hex[:8]
    return cell


def code_cell(source: str) -> nbformat.NotebookNode:
    cell = nbformat.v4.new_code_cell(source=source)
    cell["id"] = uuid.uuid4().hex[:8]
    return cell


def find_cell_by_snippet(nb, snippet: str) -> int:
    """Return index of first cell containing snippet, or -1."""
    for i, c in enumerate(nb.cells):
        if snippet in cell_src(c):
            return i
    return -1


# ---------- L02 — IEEE 754 ---------- #

def insert_l02_ieee_754(nb_path: Path) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    # Anchor: the coercion transition-bridge is at cell 69 (`<div class="transition-bridge banner-back-to-toc">`)
    # or the h2 "2.5. 0. implicit coercion example:" at cell 71. Prefer the bridge.
    anchor_idx = find_cell_by_snippet(nb, 'id="2-5-coercion-in-python"')
    if anchor_idx < 0:
        anchor_idx = find_cell_by_snippet(nb, "2.5. 0. implicit coercion")
    if anchor_idx < 0:
        return ["L02 anchor not found — skipped"]

    new_cells = [
        md_cell(
            "## Floating-point arithmetic — IEEE 754\n\n"
            "Python's `float` type follows the IEEE 754 double-precision standard. "
            "Every float is stored as a sum of powers of two, which means some decimal "
            "numbers cannot be represented exactly. For scientific computing this matters "
            "— get it wrong and your simulation silently drifts.\n\n"
            "**The canonical example everyone gets bitten by:**"
        ),
        code_cell(
            "0.1 + 0.2 == 0.3"
        ),
        code_cell(
            "0.1 + 0.2  # what you actually get"
        ),
        md_cell(
            "0.1 and 0.2 cannot be written exactly in base-2; their sum carries that imprecision. "
            "The result is `0.30000000000000004`, not `0.3`.\n\n"
            "**Rule : never compare floats with `==`.** Use `math.isclose()` for scalar floats, "
            "`numpy.isclose()` or `numpy.testing.assert_allclose()` for arrays."
        ),
        code_cell(
            "import math\n"
            "math.isclose(0.1 + 0.2, 0.3)"
        ),
        md_cell(
            "`math.isclose` takes optional `rel_tol` (default `1e-9`) and `abs_tol` (default `0`) "
            "arguments. For arrays, prefer `numpy.isclose` which accepts the same parameters and "
            "broadcasts them element-wise.\n\n"
            "Related pitfalls to keep in mind :\n\n"
            "- **Catastrophic cancellation** : subtracting two nearly equal floats amplifies the "
            "relative error dramatically (e.g. computing $1 - \\cos(x)$ for small $x$).\n"
            "- **Machine epsilon** : `sys.float_info.epsilon` (~2.22e-16) is the smallest `float` "
            "such that `1.0 + eps != 1.0`. Any computation accurate below that threshold is noise.\n"
            "- **Accumulated rounding** : summing N floats introduces error that grows with N; "
            "use `math.fsum(iterable)` for a numerically stable sum."
        ),
    ]
    for idx, nc in enumerate(new_cells):
        nb.cells.insert(anchor_idx + idx, nc)
    changes.append(f"L02 cell {anchor_idx}: inserted {len(new_cells)} IEEE 754 cells")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


# ---------- L07 — mutable default + LEGB ---------- #

def insert_l07_pedagogy(nb_path: Path) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    # 1. Mutable default argument section — insert before the greeting() SyntaxError cell
    greeting_idx = find_cell_by_snippet(nb, "def greeting(name, title='Mr.')")
    if greeting_idx < 0:
        greeting_idx = find_cell_by_snippet(nb, "default='Mr.'")

    mutable_default_cells = [
        md_cell(
            "### ⚠️ Pitfall : mutable default arguments\n\n"
            "Python evaluates a function's default arguments **once**, at the moment the function "
            "is defined — not each time it is called. If the default is a mutable object (list, "
            "dict, set), **that same object is reused across every call**. This is the single most "
            "common Python footgun.\n\n"
            "**Watch what happens with a mutable default :**"
        ),
        code_cell(
            "def append_to(elem, lst=[]):\n"
            "    lst.append(elem)\n"
            "    return lst\n"
            "\n"
            "print(append_to(1))  # expected [1]\n"
            "print(append_to(2))  # expected [2], actually [1, 2]\n"
            "print(append_to(3))  # expected [3], actually [1, 2, 3]"
        ),
        md_cell(
            "The list `[]` was created once when `append_to` was defined; every call mutates it.\n\n"
            "**Fix : use `None` as a sentinel and build a fresh container inside the function.**"
        ),
        code_cell(
            "def append_to(elem, lst=None):\n"
            "    if lst is None:\n"
            "        lst = []\n"
            "    lst.append(elem)\n"
            "    return lst\n"
            "\n"
            "print(append_to(1))  # [1]\n"
            "print(append_to(2))  # [2]\n"
            "print(append_to(3))  # [3]"
        ),
        md_cell(
            "Same rule applies to `dict`, `set`, any instance of a mutable class. "
            "Immutable defaults (`None`, numbers, strings, tuples, `frozenset`) are safe."
        ),
    ]
    if greeting_idx >= 0:
        for idx, nc in enumerate(mutable_default_cells):
            nb.cells.insert(greeting_idx + idx, nc)
        changes.append(
            f"L07 cell {greeting_idx}: inserted {len(mutable_default_cells)} mutable-default cells"
        )

    # 2. LEGB + nonlocal — insert before the final "exercises" section
    # Look for an anchor like a last transition-bridge or an exercise header
    legb_cells = [
        md_cell(
            "### Name resolution : the LEGB rule\n\n"
            "When Python looks up a name, it searches four scopes in order :\n\n"
            "- **L**ocal — the current function's own scope\n"
            "- **E**nclosing — any outer function(s) (closures)\n"
            "- **G**lobal — the module\n"
            "- **B**uilt-in — names from `builtins` (`print`, `len`, `range`, ...)\n\n"
            "Reading a name just walks this chain. **Writing** is the subtle part : an assignment "
            "inside a function creates a local by default. To write to the enclosing scope use "
            "`nonlocal`; to write to the global scope use `global`."
        ),
        code_cell(
            "def outer():\n"
            "    x = 1\n"
            "    def inner_read():\n"
            "        return x          # reads enclosing x -> 1\n"
            "    def inner_write():\n"
            "        x = 99            # creates a LOCAL x; enclosing x untouched\n"
            "    def inner_nonlocal():\n"
            "        nonlocal x\n"
            "        x = 42            # rebinds the enclosing x\n"
            "    print('read:', inner_read())\n"
            "    inner_write()\n"
            "    print('after write:', x)\n"
            "    inner_nonlocal()\n"
            "    print('after nonlocal:', x)\n"
            "\n"
            "outer()"
        ),
        md_cell(
            "Use `nonlocal` when you have a genuine closure (counter, cache, state machine) and "
            "need the inner function to mutate the captured variable. Prefer **passing state "
            "explicitly** when you can — a function that reaches up multiple scopes is harder "
            "to reason about than one that takes its inputs as parameters.\n\n"
            "`global` is the heavy hammer : use it only when the top-level module truly owns the "
            "state (configuration flags, caches at module scope). Overuse of `global` is the "
            "surest sign a program should have been structured as a class or a closure."
        ),
    ]

    # Anchor : find a section-end bridge near the end of the notebook
    # Try appending before "Key takeaways" or similar end markers.
    end_anchor = find_cell_by_snippet(nb, "Key takeaways")
    if end_anchor < 0:
        end_anchor = find_cell_by_snippet(nb, "# KEY TAKEAWAYS")
    if end_anchor < 0:
        # Fall back : append before the last cell
        end_anchor = len(nb.cells) - 1

    # Re-calc end_anchor after previous inserts (we inserted earlier in the notebook)
    end_anchor_rechecked = find_cell_by_snippet(nb, "Key takeaways")
    if end_anchor_rechecked > 0:
        end_anchor = end_anchor_rechecked

    for idx, nc in enumerate(legb_cells):
        nb.cells.insert(end_anchor + idx, nc)
    changes.append(f"L07 cell {end_anchor}: inserted {len(legb_cells)} LEGB cells")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


# ---------- C1 / C2 — mapping banner ---------- #

def insert_mapping_banner(nb_path: Path, mapping_html: str) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    # Insert as second cell (after YAML raw frontmatter at position 0)
    banner = md_cell(mapping_html)
    nb.cells.insert(1, banner)
    changes.append(f"{nb_path.name}: inserted mapping banner at position 1")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


# ---------- algorithms-bonus — complexity table ---------- #

def append_complexity_table(nb_path: Path) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    table = md_cell(
        "## Expected complexities\n\n"
        "A good grad-level solution comes with its complexity analysis — if you skip this, "
        "half the exercise is missing. Here is the expected time and space complexity for each "
        "problem (big-O, worst case).\n\n"
        "| # | Problem | Time | Space |\n"
        "|---|---|---|---|\n"
        "| 1 | Perfect numbers | $O(n\\sqrt{n})$ | $O(1)$ |\n"
        "| 2 | Sieve of Eratosthenes | $O(n \\log \\log n)$ | $O(n)$ |\n"
        "| 3 | Twin / cousin / sexy primes | $O(n \\log \\log n)$ | $O(n)$ |\n"
        "| 4 | Sum of digits (recursive) | $O(\\log n)$ | $O(\\log n)$ |\n"
        "| 5 | Decimal → binary conversion | $O(\\log n)$ | $O(\\log n)$ |\n"
        "| 6 | Fibonacci (memoized) | $O(n)$ | $O(n)$ |\n"
        "| 7 | Permutations | $O(n \\cdot n!)$ | $O(n \\cdot n!)$ |\n"
        "| 8 | Pascal's triangle | $O(n^2)$ | $O(n^2)$ |\n"
        "| 9 | Contains all (sieve-based check) | $O(n)$ | $O(n)$ |\n"
        "| 10 | Insertion sort | $O(n^2)$ | $O(1)$ |\n"
        "| 11 | Sudoku backtracking | $O(9^{n^2})$ worst, far better in practice | $O(n^2)$ |\n"
        "| 12 | $n$-Queens | $O(n!)$ worst, far better with pruning | $O(n)$ |\n"
        "| 13 | 0/1 Knapsack DP | $O(nW)$ | $O(nW)$ |\n"
        "| 14 | TSP bitmask DP | $O(n^2 \\cdot 2^n)$ | $O(n \\cdot 2^n)$ |\n"
        "| 15 | Word Break DP | $O(n^2)$ | $O(n)$ |\n\n"
        "**Idiomatic Python 3.15 picks :**\n\n"
        "- DP top-down : `@functools.cache` on a recursive function (Python 3.9+) is shorter and "
        "often as fast as a hand-rolled memo dict.\n"
        "- DP bottom-up : a `list` or 2D `list` as the DP table — the explicit version is often "
        "clearer and uses less memory than the memoized recursion.\n"
        "- Primes : for larger $n$, compare your sieve to `sympy.sieve` / `sympy.primerange`.\n"
        "- Permutations : `itertools.permutations` before your own backtracker.\n"
        "- Priority queues : `heapq`, not a hand-rolled heap.\n"
        "- Deques : `collections.deque`, O(1) on both ends.\n"
        "- Binary search : `bisect.bisect_left` / `bisect.bisect_right` before writing your own.\n\n"
        "After you solve each problem, compare your solution's `%timeit` to the stdlib equivalent "
        "— that is where the real learning happens."
    )
    nb.cells.append(table)
    changes.append(f"{nb_path.name}: appended complexity table")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def main() -> int:
    report = {}
    report["02-variables"] = insert_l02_ieee_754(ROOT / "lectures" / "02-variables.ipynb")
    report["07-functions"] = insert_l07_pedagogy(ROOT / "lectures" / "07-functions.ipynb")

    c1_banner = (
        '::: {.callout-note}\n'
        '## Lesson mapping\n\n'
        'These exercises map onto the course as follows :\n\n'
        '- **#1-#18** build on **L02-L05** — variables, strings, lists, higher-order functions\n'
        '- **#19-#31** build on **L06** — flow control, loops, comprehensions\n'
        '- **#32-#45** build on **L07-L08** — functions, modules, recursion, lambda\n\n'
        'For each exercise, aim to write : (1) a markdown cell restating the problem in your own '
        'words, (2) a code cell with your solution, (3) 2-3 `assert` statements that pin down the '
        'behaviour (edge cases, empty input, large input).\n'
        ':::'
    )
    report["challenge-1"] = insert_mapping_banner(
        ROOT / "supplements" / "challenge-1.ipynb", c1_banner
    )

    c2_banner = (
        '::: {.callout-note}\n'
        '## Lesson mapping\n\n'
        'These exercises map onto the course as follows :\n\n'
        '- **Q1-Q8** build on **L05-L07** — data types, functions, basic I/O\n'
        '- **Q9-Q18** build on **L07-L09** — functions, recursion, errors\n'
        '- **Q19-Q25** build on **L13-L14** — OOP, comprehensions, generators\n\n'
        'For each exercise : (1) restate the problem, (2) solve it, (3) write 2-3 `assert` '
        'statements that pin the behaviour. Mix your own tests with the examples given in the '
        'problem statement.\n'
        ':::'
    )
    report["challenge-2"] = insert_mapping_banner(
        ROOT / "supplements" / "challenge-2.ipynb", c2_banner
    )

    report["algorithms-bonus"] = append_complexity_table(
        ROOT / "supplements" / "algorithms-bonus.ipynb"
    )

    print("Passe 3.4 — Pédagogie manquante report")
    print("=" * 60)
    total = 0
    for nb, changes in report.items():
        if changes and changes != ["unchanged"]:
            print(f"\n{nb}:")
            for c in changes:
                print(f"  {c}")
                total += 1
        else:
            print(f"\n{nb}: {changes[0] if changes else 'no changes'}")
    print(f"\n{'=' * 60}\nTotal insertions : {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

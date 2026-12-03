"""Editorial batch 4 — rebuild Challenge 3 as Python-feature exercises.

The old C3 was an algorithms problem set (perfect numbers, primes,
binary recursion, Sudoku-style problems) — good content, wrong file.
Move it to a new supplements/algorithms-bonus.ipynb as optional
algorithmic drills, and rewrite C3 with 15 exercises that actually
drill the Advanced Python lecture topics (L13 OOP, L14 comprehensions,
L16 decorators / context managers / generators).

Exercises designed by the writer-cap audit — see the commit message
for the mapping to lecture topics.

Idempotent: C3 regenerates only if the batch-sentinel is absent.
"""

from __future__ import annotations
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
C3_PATH = ROOT / "supplements" / "challenge-3.ipynb"
BONUS_PATH = ROOT / "supplements" / "algorithms-bonus.ipynb"
SENTINEL = "batch4:c3-python-features-v1"


# ----- New C3 body (markdown) -----

C3_BODY = f"""<!-- {SENTINEL} -->
# Challenge 3 — Advanced Python

These exercises drill the Advanced Python lecture topics (L13 object-oriented programming, L14 list comprehensions and generators, L16 decorators and context managers). Difficulty tiers reflect conceptual depth, not line count:

- ★ — single feature in isolation
- ★★ — feature + a wrinkle (composition, state, exception safety)
- ★★★ — feature plus the surrounding protocol (dunders, iterator state machines)

> 💡 **Looking for the old C3 problems?** The algorithm-focused problems (perfect numbers, primes, Sudoku, N-Queens, Knapsack, TSP, Word Break) now live in [`algorithms-bonus.ipynb`](algorithms-bonus.html) as optional algorithmic drills.

---

## 1. `@property` for a `Temperature` class ★

Write a `Temperature` class storing Celsius internally. Expose `celsius` and `fahrenheit` as properties with both getter and setter; the setter must reject values below `-273.15` (absolute zero) with a `ValueError`.

```python
t = Temperature()
t.fahrenheit = 32
print(t.celsius)          # expected: 0.0
t.celsius = -300          # expected: raises ValueError
```

## 2. Timing decorator ★

Write `@timer` that prints `"<func_name> took <elapsed>s"` after the wrapped function returns, and returns the original return value unchanged.

```python
@timer
def slow():
    time.sleep(0.1)
    return 42

slow()
# prints: slow took 0.10s   (approx)
# returns: 42
```

## 3. Retry decorator with arguments ★★

Write `@retry(times=3, exceptions=(ValueError,))` that re-invokes the wrapped function up to `times` attempts on the listed exceptions, and re-raises the last exception if all attempts fail.

```python
@retry(times=2)
def flaky():
    raise ValueError("x")

flaky()
# expected: raises ValueError("x") after two attempts
```

## 4. `@classmethod` alternative constructor ★

Write a `Date` class with `__init__(self, year, month, day)` and a `@classmethod from_string(cls, s)` that parses `"YYYY-MM-DD"` and returns a `Date` instance.

```python
Date.from_string("2026-12-03")
# expected: Date(2026, 12, 3)
```

## 5. `@staticmethod` validator ★

Add `@staticmethod is_valid_date(s)` to the `Date` class from #4; it returns `True` iff `s` matches `"YYYY-MM-DD"` **and** is a real calendar date.

```python
Date.is_valid_date("2026-02-30")   # expected: False
Date.is_valid_date("2026-03-01")   # expected: True
```

## 6. `@contextmanager` for timing a block ★★

Write a context manager `timed_block(label)` using `@contextlib.contextmanager` that prints `"<label>: <elapsed>s"` on exit — even if the block raises an exception.

```python
with timed_block("compute"):
    sum(range(10_000))
# prints: compute: 0.001s   (approx)
```

## 7. `__enter__` / `__exit__` file-like manager ★★

Write a class `Tee` that, given two file paths, opens both on `__enter__`, returns an object whose `.write(s)` writes to both, and closes both on `__exit__` — closing both even if one close call raises.

```python
with Tee("a.txt", "b.txt") as t:
    t.write("hi")
# expected: both files contain "hi", both closed after the block
```

## 8. `yield` — Fibonacci generator ★

Write a generator `fib()` that yields Fibonacci numbers indefinitely.

```python
import itertools
list(itertools.islice(fib(), 7))
# expected: [0, 1, 1, 2, 3, 5, 8]
```

## 9. `yield from` — tree flattener ★★

Write a generator `flatten(nested)` that yields leaf values from an arbitrarily nested list of ints, using `yield from` for the recursive step.

```python
list(flatten([1, [2, [3, 4], 5], 6]))
# expected: [1, 2, 3, 4, 5, 6]
```

## 10. Generator expression vs list comprehension ★

Given `data = range(10_000_000)`, write both (a) a list comprehension and (b) a generator expression that compute the sum of squares of even numbers. Then explain in one sentence why the generator version uses O(1) memory while the list comprehension uses O(n).

```python
def sum_sq_even(data):
    lc  = [x*x for x in data if x % 2 == 0]
    ge  = (x*x for x in data if x % 2 == 0)
    return sum(lc), sum(ge)
```

## 11. `__iter__` / `__next__` custom iterable ★★★

Write a class `Countdown(n)` implementing the iterator protocol **directly** (no `yield`) that yields `n, n-1, ..., 1` and raises `StopIteration` after.

```python
list(Countdown(3))
# expected: [3, 2, 1]
```

## 12. `@dataclass` with `field(default_factory=list)` ★

Write a `@dataclass` `ShoppingCart` with fields `owner: str` and `items: list[str]` defaulting to an empty list (via `field(default_factory=list)`), and add an `add(self, item)` method.

```python
c = ShoppingCart(owner="Ada")
c.add("milk")
c.items    # expected: ["milk"]
```

## 13. `functools.wraps` + `lru_cache` ★★

Write a decorator `@logged_cache(maxsize=128)` that composes `functools.lru_cache` with a logging layer printing `"HIT"` or `"MISS"` on each call. Preserve the wrapped function's `__name__` and `__doc__` using `functools.wraps`.

```python
@logged_cache()
def sq(x):
    "square"
    return x * x

sq(3)          # prints: MISS
sq(3)          # prints: HIT
sq.__doc__     # expected: "square"
```

## 14. `functools.reduce` + `*args` unpacking ★★

Write `compose(*funcs)` that returns a function equal to the left-to-right composition of its arguments, implemented with `functools.reduce`. `compose()` with no arguments must return the identity function.

```python
compose(str.strip, str.lower)("  Hello ")
# expected: "hello"
```

## 15. Dunder-complete `Vector` with `__slots__` ★★★

Write a 2D `Vector` class with `__slots__ = ("x", "y")`, implementing `__repr__`, `__eq__`, `__lt__` (lexicographic), `__add__`, and `__hash__` (consistent with `__eq__`). Verify that `Vector(1, 2).__dict__` raises `AttributeError` (which is what `__slots__` enforces).

```python
sorted([Vector(2, 1), Vector(1, 5), Vector(1, 2)])
# expected: [Vector(1, 2), Vector(1, 5), Vector(2, 1)]
hash(Vector(1, 2)) == hash(Vector(1, 2))   # expected: True
```

---

## How to work these

Treat each exercise as a self-contained micro-project:

1. Write the solution in a cell below the exercise.
2. Write 2–3 assert-style checks that would fail if your implementation were wrong (expected output, edge case, error path).
3. Run the checks.

If stuck: the matching lecture section has the pattern you need. For decorators that's L16 §1–§2; for context managers L16 §5–§6; for generators L14 §3; for dataclasses and `__slots__` L13 §6 plus L16 §7.
"""


# ----- Algorithms bonus: description + a wrapper around the old C3 body -----

ALGO_DESC = (
    "Classical algorithms practice — perfect numbers, primes, "
    "recursive conversions, backtracking (Sudoku, N-Queens), "
    "dynamic programming (Knapsack, TSP, Word Break). Optional "
    "algorithmic drills, not graded advanced-Python content."
)

ALGO_INTRO = """# Algorithms bonus — optional drills

> 💡 These problems were previously the content of Challenge 3. They are classical algorithms exercises, not Python-feature exercises — they test whether you can design recursion, memoisation, backtracking, and dynamic programming, not whether you understand decorators or generators. They are preserved here for students who want algorithmic practice. **Challenge 3** now covers Advanced Python language features; see [`challenge-3.html`](challenge-3.html) for that.

Difficulty ramps from "write a function" (perfect numbers, primes) through recursive conversions to classical NP-hard-ish problems solved with backtracking or DP (N-Queens, Knapsack, TSP, Word Break).

---
"""


def main() -> None:
    # Read original C3 to extract the current (old) markdown body
    c3_nb = json.loads(C3_PATH.read_text(encoding="utf-8"))

    # Idempotent skip
    for cell in c3_nb["cells"]:
        src = "".join(cell.get("source", [])) if isinstance(cell.get("source", []), list) else cell.get("source", "")
        if SENTINEL in src:
            print("C3 already carries sentinel — skipping (idempotent).")
            return

    # Find the markdown cell holding the old body (first non-raw cell with H1 "Challenge 3" or "PyPro: Challenge 3")
    old_body = ""
    for cell in c3_nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        if "Challenge 3" in src or "PyPro challenges" in src:
            old_body = src
            break

    if not old_body:
        print("Could not locate the old C3 body — aborting.")
        return

    # ---------- Build the algorithms-bonus notebook ----------
    if not BONUS_PATH.exists():
        bonus_nb = {
            "cells": [
                {
                    "cell_type": "raw",
                    "metadata": {"raw_mimetype": "text/restructuredtext"},
                    "source": [
                        "---\n",
                        "# pypro-description-v1\n",
                        f'description: "{ALGO_DESC}"\n',
                        "---\n",
                    ],
                },
                {
                    "cell_type": "markdown",
                    "metadata": {},
                    "source": ALGO_INTRO.splitlines(keepends=True),
                },
                {
                    "cell_type": "markdown",
                    "metadata": {},
                    "source": old_body.splitlines(keepends=True),
                },
            ],
            "metadata": {
                "kernelspec": {
                    "display_name": "Python 3",
                    "language": "python",
                    "name": "python3",
                },
                "language_info": {
                    "name": "python",
                    "version": "3.11",
                },
            },
            "nbformat": 4,
            "nbformat_minor": 5,
        }
        BONUS_PATH.write_text(
            json.dumps(bonus_nb, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"created {BONUS_PATH.name}")
    else:
        print(f"{BONUS_PATH.name} already exists — not touching")

    # ---------- Rewrite C3 with the new Python-feature body ----------
    # Keep the first raw description cell. Update description string
    # if present; otherwise prepend one. Replace all markdown cells
    # with the new body.
    new_cells = []
    desc_cell = None
    for cell in c3_nb["cells"]:
        if cell["cell_type"] == "raw":
            desc_cell = cell
            # Update the description to match the new content
            src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
            new_desc = (
                '---\n'
                '# pypro-description-v1\n'
                'description: "Advanced Python exercises — @property, decorators, '
                'context managers, generators, dataclasses, functools, dunder '
                'protocol, __slots__. 15 exercises mapped to L13 / L14 / L16."\n'
                '---\n'
            )
            cell["source"] = new_desc.splitlines(keepends=True)
            new_cells.append(cell)
    if desc_cell is None:
        new_cells.append({
            "cell_type": "raw",
            "metadata": {"raw_mimetype": "text/restructuredtext"},
            "source": [
                "---\n",
                "# pypro-description-v1\n",
                'description: "Advanced Python exercises — @property, decorators, '
                'context managers, generators, dataclasses, functools, dunder '
                'protocol, __slots__. 15 exercises mapped to L13 / L14 / L16."\n',
                "---\n",
            ],
        })

    new_cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": C3_BODY.splitlines(keepends=True),
    })

    c3_nb["cells"] = new_cells
    C3_PATH.write_text(
        json.dumps(c3_nb, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"rewrote {C3_PATH.name} — {len(c3_nb['cells'])} cells (15 exercises)")


if __name__ == "__main__":
    main()

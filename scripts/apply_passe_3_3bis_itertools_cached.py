"""Passe 3.3bis — reliquat Python 3.10+ : itertools + yield from en L14,
functools.cached_property en L16.

Comble les lacunes §2.3 d'AUDIT.md non couvertes par Passe 3.3 :

- L14 (pos avant key-takeaways) : section itertools (chain, product, groupby,
  accumulate, pairwise 3.10+, batched 3.12+) + section yield from delegation
- L16 (pos avant key-takeaways) : section functools.cached_property (3.8+)

Idempotent via sentinel `passe-3-3bis-v1`.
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

SENTINEL = "passe-3-3bis-v1"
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
        if '<a id="key-takeaways">' in cell_src(c):
            return i
    return -1


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


# ---------------- L14 : itertools + yield from ---------------- #

L14_CELLS = [
    md_cell(
        '## `itertools` essentials\n\n'
        'The `itertools` module in the stdlib composes iterators efficiently — '
        'no intermediate lists built in memory. Six functions cover 90 % of real-world uses.\n'
    ),
    code_cell(
        "from itertools import chain, product, groupby, accumulate\n"
        "\n"
        "# chain : concatenate iterables lazily\n"
        "flat = list(chain([1, 2], (3, 4), range(5, 7)))\n"
        "print('chain      :', flat)\n"
        "\n"
        "# product : cartesian product — the right tool when you catch yourself writing nested for-loops\n"
        "grid = list(product([0, 1], repeat=3))\n"
        "print('product 2^3:', grid)\n"
        "\n"
        "# groupby : run-length encoding on a *sorted* iterable (does not sort for you)\n"
        "data = sorted(['apple', 'ant', 'bee', 'bear', 'cat'], key=len)\n"
        "for length, group in groupby(data, key=len):\n"
        "    print(f'  length {length}: {list(group)}')\n"
        "\n"
        "# accumulate : running reduction (default is sum, pass a binary op for others)\n"
        "import operator\n"
        "print('cumsum     :', list(accumulate([1, 2, 3, 4, 5])))\n"
        "print('running max:', list(accumulate([3, 1, 4, 1, 5, 9, 2, 6], max)))\n"
        "print('cumprod    :', list(accumulate([1, 2, 3, 4], operator.mul)))\n"
    ),
    md_cell(
        'Two recent additions deserve a spotlight — they used to require hand-written recipes:\n\n'
        '- **`pairwise`** (Python 3.10+) : yields overlapping 2-windows `(x[0], x[1]), (x[1], x[2]), ...`\n'
        '- **`batched`** (Python 3.12+) : yields fixed-size chunks `(x[0], x[1], x[2]), (x[3], x[4], x[5]), ...`\n'
    ),
    code_cell(
        "from itertools import pairwise\n"
        "\n"
        "# pairwise : perfect for differences, sliding comparisons, consecutive-check\n"
        "prices = [100, 102, 105, 103, 108, 110]\n"
        "deltas = [b - a for a, b in pairwise(prices)]\n"
        "print('pairwise diffs :', deltas)\n"
        "\n"
        "# is the sequence monotonically non-decreasing?\n"
        "monotone = all(a <= b for a, b in pairwise(prices))\n"
        "print('monotone up    :', monotone)\n"
        "\n"
        "# batched requires Python 3.12+ ; fallback recipe for 3.8–3.11\n"
        "try:\n"
        "    from itertools import batched\n"
        "    print('batched(3)     :', list(batched(range(10), 3)))\n"
        "except ImportError:\n"
        "    from itertools import islice\n"
        "    def batched(iterable, n):\n"
        "        it = iter(iterable)\n"
        "        while (chunk := tuple(islice(it, n))):\n"
        "            yield chunk\n"
        "    print('batched(3)     :', list(batched(range(10), 3)), '(fallback)')\n"
    ),
    md_cell(
        'When `itertools` is the right tool, it typically delivers 5-50x speedup versus naive Python '
        'and uses $O(1)$ extra memory. The stdlib version is also C-implemented. Reach for it whenever '
        'you catch yourself writing a combinatorial nested loop, a sliding window, a fixed-size chunker, '
        'or a running reduction.\n'
    ),
    md_cell(
        '## Generator delegation — `yield from`\n\n'
        'When a generator wraps another iterable or another generator, `yield from` delegates the '
        'iteration cleanly — one line instead of a manual `for x in sub: yield x` loop. '
        'Crucial for recursive generators (tree walks, graph traversals).\n'
    ),
    code_cell(
        "def walk(tree):\n"
        '    """Depth-first traversal of a nested dict/list tree, yielding leaves."""\n'
        "    if isinstance(tree, dict):\n"
        "        for key, sub in tree.items():\n"
        "            yield from walk(sub)       # delegate to recursive call\n"
        "    elif isinstance(tree, list):\n"
        "        for item in tree:\n"
        "            yield from walk(item)\n"
        "    else:\n"
        "        yield tree                     # leaf\n"
        "\n"
        "nested = {\n"
        "    'a': [1, 2, {'nested': [3, 4]}],\n"
        "    'b': {'c': 5, 'd': [6, 7]},\n"
        "    'e': 8,\n"
        "}\n"
        "print('leaves :', list(walk(nested)))\n"
        "\n"
        "# Also used to split an input stream into sub-streams\n"
        "def numbers_then_strings(items):\n"
        "    yield from (x for x in items if isinstance(x, int))\n"
        "    yield from (x for x in items if isinstance(x, str))\n"
        "\n"
        "mixed = [1, 'a', 2, 'b', 3, 'c']\n"
        "print('regrouped :', list(numbers_then_strings(mixed)))\n"
    ),
    md_cell(
        '`yield from` also forwards `.send()` values, exception propagation, and `StopIteration` cleanly — '
        'which is why PEP 380 added it to the language in Python 3.3. It is not just syntactic sugar.\n'
    ),
]


# ---------------- L16 : functools.cached_property ---------------- #

L16_CELLS = [
    md_cell(
        '## `@functools.cached_property` (Python 3.8+)\n\n'
        'A hybrid of `@property` and `@functools.cache`. The decorated method is computed on first '
        'access and cached as an instance attribute — subsequent reads hit the instance dict directly, '
        'bypassing the descriptor. Ideal for derived values that are expensive to compute and change '
        'rarely for a given instance.\n'
    ),
    code_cell(
        "from functools import cached_property\n"
        "from time import perf_counter\n"
        "\n"
        "class Dataset:\n"
        "    def __init__(self, values: list[float]) -> None:\n"
        "        self.values = values\n"
        "\n"
        "    @cached_property\n"
        "    def expensive_stat(self) -> float:\n"
        '        """Pretend this is an O(n log n) or network-bound computation."""\n'
        "        print('  computing...')\n"
        "        return sum(x ** 2 for x in self.values) / len(self.values)\n"
        "\n"
        "ds = Dataset(list(range(1_000_000)))\n"
        "\n"
        "t0 = perf_counter()\n"
        "print('first access  :', ds.expensive_stat)\n"
        "print(f'  took {(perf_counter() - t0) * 1000:.2f} ms')\n"
        "\n"
        "t0 = perf_counter()\n"
        "print('second access :', ds.expensive_stat)\n"
        "print(f'  took {(perf_counter() - t0) * 1e6:.2f} us (dict lookup only)')\n"
    ),
    md_cell(
        'Key differences with `@property` and `@cache` :\n\n'
        '- **vs `@property`** : `cached_property` stores in `instance.__dict__`, so no recompute on each access. '
        '`@property` recomputes every time.\n'
        '- **vs `@functools.cache` on a method** : `@cache` caches globally (across all instances) and '
        'requires hashable `self`. `cached_property` caches per-instance in the instance dict.\n'
        '- **Invalidation** : `del instance.attrname` clears the cache for that instance. The next access recomputes.\n'
        '- **Mutation hazard** : if the underlying data changes after first access, the cached value is now stale. '
        '`cached_property` has no automatic invalidation on dependency change.\n\n'
        'Does **not** work on classes with `__slots__` unless you add the name to `__slots__` — the cache needs '
        'a dict to write to.\n'
    ),
    code_cell(
        "# Invalidation demo\n"
        "ds.values = [0.0]                       # underlying data changed\n"
        "print('stale cached  :', ds.expensive_stat)\n"
        "del ds.expensive_stat                   # invalidate\n"
        "print('recomputed    :', ds.expensive_stat)\n"
    ),
]


# ---------------- Application ---------------- #

def apply_section(nb_path: Path, cells: list, label: str) -> list[str]:
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    pos = find_key_takeaways_pos(nb)
    if pos < 0:
        return [f"{label}: anchor not found, SKIPPED"]
    for i, nc in enumerate(cells):
        nb.cells.insert(pos + i, nc)
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return [f"{label}: inserted {len(cells)} cells at pos {pos}"]


def main() -> int:
    report = {}
    report["L14 itertools + yield from"] = apply_section(
        ROOT / "lectures" / "14-comprehensions.ipynb", L14_CELLS, "L14",
    )
    report["L16 functools.cached_property"] = apply_section(
        ROOT / "lectures" / "16-decorators.ipynb", L16_CELLS, "L16",
    )

    print("Passe 3.3bis - itertools + yield from + cached_property")
    print("=" * 60)
    total = 0
    for section, changes in report.items():
        print(f"\n{section}:")
        for c in changes:
            print(f"  {c}")
            if "inserted" in c:
                total += int(c.split("inserted ")[1].split(" cells")[0])
    print(f"\n{'=' * 60}\nTotal cells inserted: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

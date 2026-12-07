"""Passe async — asyncio + TaskGroup + async with en L17.

Nouvelle section 'Async I/O — asyncio.TaskGroup (Python 3.11+)' inseree
juste avant la section '6. Practice exercises' de L17. Motive par
l'audit §2.3 (asynchrone absent du cours) et par le besoin pratique
(L17 fait du fetch HTTP sequentiel ; version concurrente = async).

Pas de requests reseau reel : asyncio.sleep simule l'I/O pour que
la CI nbconvert passe.

Idempotent via sentinel `passe-async-v1`.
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

SENTINEL = "passe-async-v1"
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


def find_practice_anchor(nb) -> int:
    for i, c in enumerate(nb.cells):
        if '<a id="6-practice-exercises">' in cell_src(c):
            return i
    return -1


L17_ASYNC_CELLS = [
    md_cell(
        '<a id="async-asyncio-taskgroup"></a>\n\n'
        '## Bonus — Async I/O with `asyncio.TaskGroup` (Python 3.11+)\n\n'
        'The HTTP fetches above are **sequential** : each `requests.get(url)` blocks the interpreter '
        'until the response comes back. If you need to fetch 20 URLs, the total wall time is roughly '
        '20 × (network latency), even though your CPU is idle 99 % of the time.\n\n'
        '`asyncio` solves this. Async functions (`async def`) can **yield control** at every `await` '
        'point, letting the event loop run other coroutines in parallel while they wait on I/O. '
        'This is not threading — there is still one thread — but it eliminates the dead time of '
        'blocking I/O calls. Essential when you are I/O-bound (network, disk, subprocess).\n'
    ),
    code_cell(
        "import asyncio\n"
        "from time import perf_counter\n"
        "\n"
        "async def fetch(url: str, delay: float) -> str:\n"
        '    """Simulate an HTTP fetch that takes `delay` seconds."""\n'
        "    await asyncio.sleep(delay)              # yields control to the event loop\n"
        '    return f"response from {url}"\n'
        "\n"
        "urls = [\n"
        '    ("api.example.com/a", 0.3),\n'
        '    ("api.example.com/b", 0.4),\n'
        '    ("api.example.com/c", 0.2),\n'
        '    ("api.example.com/d", 0.5),\n'
        "]\n"
        "\n"
        "# --- Sequential : one at a time ---\n"
        "# In Jupyter, `await` works at top level (IPython kernel runs an event loop).\n"
        "# In a plain .py script, wrap in `asyncio.run(sequential())`.\n"
        "async def sequential():\n"
        "    results = []\n"
        "    for url, d in urls:\n"
        "        results.append(await fetch(url, d))\n"
        "    return results\n"
        "\n"
        "t0 = perf_counter()\n"
        "seq_results = await sequential()\n"
        "t_seq = perf_counter() - t0\n"
        "print(f'sequential : {t_seq:.2f}s  (= sum of delays)')\n"
    ),
    code_cell(
        "# --- Concurrent : TaskGroup (Python 3.11+) ---\n"
        "async def concurrent_taskgroup():\n"
        "    async with asyncio.TaskGroup() as tg:\n"
        "        tasks = [tg.create_task(fetch(u, d)) for u, d in urls]\n"
        "    # all tasks complete here; .result() is safe\n"
        "    return [t.result() for t in tasks]\n"
        "\n"
        "t0 = perf_counter()\n"
        "concurrent_results = await concurrent_taskgroup()\n"
        "t_conc = perf_counter() - t0\n"
        "print(f'concurrent : {t_conc:.2f}s  (= max of delays)')\n"
        "print(f'speedup    : {t_seq / t_conc:.1f}x')\n"
    ),
    md_cell(
        'Three rules that cover the common cases :\n\n'
        '- **`async def`** declares a coroutine. Calling it returns a coroutine object — nothing runs '
        'until you `await` it, `asyncio.run(...)` it, or schedule it as a task.\n'
        '- **`await`** can only appear inside `async def`. It is where the function may yield to the '
        'event loop. Mixing blocking sync calls (`time.sleep`, `requests.get`) in a coroutine blocks '
        'the whole loop — defeats the purpose. Use `asyncio.sleep`, `aiohttp.ClientSession`, `httpx.AsyncClient`.\n'
        '- **`asyncio.TaskGroup`** (Python 3.11+) replaces `asyncio.gather(...)` for structured concurrency : '
        'child tasks are tied to the group scope, cancellation propagates automatically, and simultaneous '
        'failures surface as an `ExceptionGroup` (see L09).\n'
    ),
    md_cell(
        '## `async with` and `@asynccontextmanager`\n\n'
        'Just as `with` scopes a synchronous resource via `__enter__` / `__exit__`, `async with` scopes '
        'an **async** resource via `__aenter__` / `__aexit__`. `@contextlib.asynccontextmanager` lets '
        'you build one from a generator, mirroring `@contextmanager`.\n\n'
        '```python\n'
        'from contextlib import asynccontextmanager\n'
        'import aiohttp\n'
        '\n'
        '@asynccontextmanager\n'
        'async def api_session(base_url: str):\n'
        '    async with aiohttp.ClientSession(base_url) as session:\n'
        '        yield session                     # the `with` body runs here\n'
        '        # cleanup after yield, if any\n'
        '\n'
        'async def main():\n'
        '    async with api_session("https://api.example.com") as session:\n'
        '        async with session.get("/users") as resp:\n'
        '            data = await resp.json()\n'
        '    return data\n'
        '```\n'
        '\n'
        'For scientific data work, the common async stack is **`httpx`** (requests-compatible async '
        'HTTP), **`aiofiles`** (async file I/O), **`asyncpg`** (async PostgreSQL), and **`anyio`** '
        '(abstraction over `asyncio` and `trio`). Async pays off when you have many independent I/O '
        'operations ; for CPU-bound work (NumPy, scikit-learn, pandas), use `concurrent.futures` or '
        '`joblib` instead.\n'
    ),
]


def main() -> int:
    nb_path = ROOT / "lectures" / "17-data-apis.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        print("L17 async: unchanged")
        return 0
    pos = find_practice_anchor(nb)
    if pos < 0:
        print("L17: '6-practice-exercises' anchor not found, SKIPPED")
        return 1
    for i, nc in enumerate(L17_ASYNC_CELLS):
        nb.cells.insert(pos + i, nc)
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    print(f"L17 async: inserted {len(L17_ASYNC_CELLS)} cells at pos {pos}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

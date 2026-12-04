"""Insert a brief descriptive intro cell before the 'What you'll learn'
block in every lecture.

Two or three in-voice sentences introducing the lecture's topic and
framing *why* it follows the previous one. Sits between the lecture
title and the learn-block so the page opens on prose, not boilerplate.

Idempotent via <!-- lecture-intro-v1 --> sentinel.
"""
from __future__ import annotations
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SENTINEL = "lecture-intro-v1"

INTROS = {
    "lectures/00-shell.ipynb":
        "Before anything Python, the shell. Every script you'll write gets launched from a prompt, every file manipulated from one, every environment configured through one. This lecture gets you comfortable moving through a filesystem by typing instead of pointing.",
    "lectures/01-intro-python.ipynb":
        "Python is what happens when you type `python` at that prompt. The REPL, Jupyter, and the interpreter it all runs on — this lecture frames them as three doors into the same room, and gets you writing your first expressions.",
    "lectures/02-variables.ipynb":
        "Values have types. Names bind to values. Mutation changes what a name sees. These three ideas — which Python treats differently from most languages people arrive here from — are the lecture's whole job.",
    "lectures/03-strings-files.ipynb":
        "Text in memory and text on disk are the same conversation, mediated by a single interface. This lecture covers both — string slicing and `f`-strings on the memory side, `pathlib` and `open()` on the disk side — and the moments they meet.",
    "lectures/04-git.ipynb":
        "Research code without version control is research code that eats itself. This lecture gives you the local Git workflow (`commit`, `diff`, `log`, `branch`) plus the remote-repository patterns you need to collaborate on GitHub.",
    "lectures/05-containers.ipynb":
        "Lists, tuples, dicts, sets — and the iteration protocol that unifies them. More time goes to *when to reach for which* than to syntax, because the choice is where real Python code lives or dies.",
    "lectures/06-flow-control.ipynb":
        "Decisions and repetition, which together express every straight-line algorithm. `if`, `for`, `while`, `break`, `continue`, and the `else`-on-loops idiom that confuses everyone once — covered in order, with the common wrinkles called out as they arrive.",
    "lectures/07-functions.ipynb":
        "The moment code you want to reuse appears twice, it needs a name. This lecture is about giving code names at three scales: `def` for logic, `import` for files, and a package directory for everything you'd ship.",
    "lectures/08-recursion-lambda.ipynb":
        "Two patterns from the functional half of Python's heritage. Recursion for anything that calls itself — the call stack, base cases, when iteration beats it — and `lambda` for the throwaway function that only needs to live for a line.",
    "lectures/09-errors-debugging.ipynb":
        "Code that fails loudly beats code that fails silently. This lecture covers both halves: `try`/`except` for errors you can anticipate, and the debugger plus traceback reading for the ones you can't.",
    "lectures/10-numpy-1.ipynb":
        "The moment Python starts to feel fast. `ndarray`, dtypes, shapes, element-wise operations, and the indexing idioms — all the pieces you need to compute on arrays instead of iterating over them.",
    "lectures/11-numpy-2.ipynb":
        "What makes NumPy actually powerful in practice: broadcasting, `numpy.linalg`, axis-aware aggregations, random-number generation, and performance measurement with `%timeit`. Builds strictly on Lecture 10 — we don't re-teach the basics here.",
    "lectures/12-matplotlib.ipynb":
        "The figure-axes model, the plotting commands that matter, and the conventions that separate a publication-ready plot from a merely visible one. Default style is the enemy; this lecture names the alternatives.",
    "lectures/13-oop.ipynb":
        "Classes bind state and behaviour to a single name. This lecture covers the mechanics — `__init__`, methods, inheritance, properties, dunder methods — and *when* to reach for a class versus a function with arguments.",
    "lectures/14-comprehensions.ipynb":
        "Two compressions of the same idea: build a container out of a for-loop, or produce values one at a time without building the container. Both appear constantly in data pipelines; this lecture makes the choice between them explicit.",
    "lectures/15-pandas.ipynb":
        "`Series` and `DataFrame` — tabular data with labels, missing values, and all the ergonomics NumPy intentionally leaves out. Groupby, join, merge, read CSV / Parquet, handle NaN; the practical workflow for data that arrives in rows and columns.",
    "lectures/16-decorators.ipynb":
        "Two syntactic hooks Python gives you for cross-cutting behaviour: `@decorator` to wrap behaviour around a function, `with` block to guarantee setup and cleanup around code. Both run production scientific code.",
    "lectures/17-data-apis.ipynb":
        "How data gets into your Python session from the world. File formats (`csv`, `json`, Parquet) and HTTP APIs (`requests`, REST patterns, rate limits, authentication) — the last mile between an external source and the array or `DataFrame` you actually want.",
}


def cell_text(cell: dict) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def make_intro_cell(prose: str) -> dict:
    body = f'<!-- {SENTINEL} -->\n<div class="lecture-intro">\n\n{prose}\n\n</div>\n'
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": body.splitlines(keepends=True),
    }


def process(path: pathlib.Path, prose: str) -> str:
    nb = json.loads(path.read_text(encoding="utf-8"))
    # Idempotent
    for c in nb["cells"]:
        if cell_text(c).find(SENTINEL) >= 0:
            return "unchanged"

    # Locate the learn-block cell (first markdown with learn-block class)
    insert_at = None
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "markdown":
            continue
        if "learn-block" in cell_text(c):
            insert_at = i
            break
    if insert_at is None:
        return "no-learn-block"

    nb["cells"].insert(insert_at, make_intro_cell(prose))
    path.write_text(
        json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return "inserted"


def main() -> None:
    counts = {"inserted": 0, "unchanged": 0, "no-learn-block": 0, "missing": 0}
    for rel, prose in INTROS.items():
        p = ROOT / rel
        if not p.exists():
            print(f"MISSING: {rel}")
            counts["missing"] += 1
            continue
        status = process(p, prose)
        print(f"{status:14s} {rel}")
        counts[status] = counts.get(status, 0) + 1
    print(f"\ndone — {counts['inserted']} inserted, "
          f"{counts['unchanged']} already had it, "
          f"{counts['no-learn-block']} missing learn-block, "
          f"{counts['missing']} missing")


if __name__ == "__main__":
    main()

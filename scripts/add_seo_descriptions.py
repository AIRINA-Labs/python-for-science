"""Inject per-lecture SEO descriptions into each Jupyter notebook.

Strategy: insert a raw cell at position 0 with YAML front matter
containing `description: "..."` so Quarto emits <meta name="description">,
og:description, and twitter:description for every lecture + supplement.

Idempotent: a sentinel line (`# pypro-description-v1`) inside the raw
cell is checked before insertion so re-running is a no-op.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SENTINEL = "pypro-description-v1"

DESCRIPTIONS = {
    # ---- lectures ----
    "lectures/00-shell.ipynb":
        "Navigate the Unix/Linux filesystem with cd, ls, grep, and pipes. "
        "The minimum shell literacy every scientific Python user needs.",
    "lectures/01-intro-python.ipynb":
        "Python interpreters, the REPL mindset, Jupyter notebooks, and your "
        "first scripts. The starting point for scientific Python.",
    "lectures/02-variables.ipynb":
        "Dynamic typing in Python: int, float, bool, str, casting rules, "
        "and multiple assignment. Foundations every user needs.",
    "lectures/03-strings-files.ipynb":
        "String slicing, f-strings, open(), and the with-statement. Read "
        "and write files from Python with clean, idiomatic patterns.",
    "lectures/04-git.ipynb":
        "init, add, commit, branches, remotes — the minimum Git literacy "
        "to track your scientific code and collaborate on a shared repo.",
    "lectures/05-containers.ipynb":
        "Lists, tuples, dicts, sets — when to reach for which Python "
        "container, and how iteration works under the hood.",
    "lectures/06-flow-control.ipynb":
        "if / elif / else, for and while loops, break and continue, and "
        "the else-on-loops idiom. Control flow in idiomatic Python.",
    "lectures/07-functions.ipynb":
        "Parameters, defaults, *args and **kwargs, imports, modules, and "
        "packages. Organize Python code so it stays maintainable.",
    "lectures/08-recursion-lambda.ipynb":
        "The call stack, base cases, lambda expressions, map and filter. "
        "Functional tools in Python with their performance tradeoffs.",
    "lectures/09-errors-debugging.ipynb":
        "Exceptions, try/except, the stack trace, and a hands-on debugger "
        "walkthrough. Diagnose and fix Python code that breaks.",
    "lectures/10-numpy-1.ipynb":
        "ndarray basics, shapes, dtypes, element-wise operations, and "
        "indexing. The NumPy core every scientific Python user needs.",
    "lectures/11-numpy-2.ipynb":
        "Broadcasting, fancy indexing, vectorization patterns, and linear "
        "algebra with numpy.linalg. Write fast, numerical Python.",
    "lectures/12-matplotlib.ipynb":
        "The pyplot interface, Figure and Axes, subplots, styling, and "
        "saving. Scientific plotting from basics to a publication-ready figure.",
    "lectures/13-oop.ipynb":
        "Classes, __init__, methods, inheritance, @property, __repr__. "
        "Object-oriented Python patterns for scientific code.",
    "lectures/14-comprehensions.ipynb":
        "Comprehension syntax, generator expressions, the yield keyword, "
        "lazy evaluation. Pythonic iteration that stays memory-efficient.",
    "lectures/15-pandas.ipynb":
        "Series and DataFrame, groupby, joins, I/O for CSV / Excel / "
        "Parquet. A practical workflow for tabular data analysis in Python.",
    "lectures/16-decorators.ipynb":
        "@decorator syntax, functools.wraps, the with-statement, "
        "contextlib. Advanced Python patterns for resource management.",
    "lectures/17-data-apis.ipynb":
        "CSV, JSON, Parquet; requests, REST APIs, rate limits, "
        "authentication. Get data into your Python pipeline from any source.",
    # ---- supplements ----
    "supplements/lab-prerequisites.ipynb":
        "Install Python, set up Jupyter or JupyterLab, and verify your "
        "environment before starting the PyPro-SCiDaS course.",
    "supplements/lab-0.ipynb":
        "A cheat sheet for Markdown, LaTeX in notebooks, and Jupyter "
        "cell types. Lightweight prerequisites for the course.",
    "supplements/challenge-1.ipynb":
        "Beginner Python exercises: variables, strings, loops, and basic "
        "I/O. A self-check for the Foundations lectures.",
    "supplements/challenge-2.ipynb":
        "Intermediate Python exercises: containers, functions, recursion, "
        "errors. A self-check for the Core Language lectures.",
    "supplements/challenge-3.ipynb":
        "Advanced Python exercises: OOP, comprehensions, generators, "
        "decorators. A self-check for the Advanced Python lectures.",
}


def build_raw_cell(description: str) -> dict:
    yaml_src = (
        f"---\n"
        f"# {SENTINEL}\n"
        f'description: "{description}"\n'
        f"---\n"
    )
    return {
        "cell_type": "raw",
        "metadata": {"raw_mimetype": "text/restructuredtext"},
        "source": yaml_src.splitlines(keepends=True),
    }


def process(path: pathlib.Path, description: str) -> str:
    nb = json.loads(path.read_text(encoding="utf-8"))
    cells = nb["cells"]

    # Idempotence: check if first cell already contains our sentinel.
    if cells and cells[0].get("cell_type") == "raw":
        src = cells[0].get("source", [])
        src_text = "".join(src) if isinstance(src, list) else src
        if SENTINEL in src_text:
            # Update the description value in case we changed it.
            new_cell = build_raw_cell(description)
            if "".join(new_cell["source"]) != src_text:
                cells[0] = new_cell
                path.write_text(
                    json.dumps(nb, indent=1, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
                return "updated"
            return "unchanged"

    # Insert new raw cell at position 0.
    cells.insert(0, build_raw_cell(description))
    path.write_text(
        json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return "inserted"


def main() -> None:
    results = {"inserted": 0, "updated": 0, "unchanged": 0, "missing": 0}
    for rel, desc in DESCRIPTIONS.items():
        p = ROOT / rel
        if not p.exists():
            print(f"MISSING: {rel}")
            results["missing"] += 1
            continue
        status = process(p, desc)
        results[status] += 1
        print(f"{status:9s} {rel}")
    print(
        f"\ndone — {results['inserted']} inserted, "
        f"{results['updated']} updated, {results['unchanged']} unchanged, "
        f"{results['missing']} missing"
    )


if __name__ == "__main__":
    main()

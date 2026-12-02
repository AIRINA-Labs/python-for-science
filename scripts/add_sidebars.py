"""Append pedagogical sidebars as Quarto callouts to the relevant lectures.

Each sidebar is a single markdown cell added after the last substantive cell
of the target lecture, framed as a Quarto callout `::: {.callout-tip
appearance="simple"}`.

Sidebars:
  - L08 recursion: Python's recursion limit + sys.setrecursionlimit
  - L13 OOP: @dataclass as a lighter alternative to writing __init__
  - L15 pandas: pyarrow dtype backend introduced in pandas 2.0
  - supplements/lab-prerequisites: uv as a modern Python installer

Idempotent via a marker string in each sidebar.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

MARKER = "pedagogical-sidebar-v1"


def sidebar_cell(title: str, body: str) -> dict:
    content = (
        f"<!-- {MARKER} -->\n"
        f"::: {{.callout-tip appearance=\"simple\"}}\n"
        f"## {title}\n\n"
        f"{body}\n"
        f":::\n"
    )
    return {
        "cell_type": "markdown",
        "metadata": {"tags": ["sidebar"]},
        "source": content.splitlines(keepends=True),
    }


SIDEBARS = {
    "lectures/08-recursion-lambda.ipynb": {
        "title": "Looking ahead: Python's recursion depth limit",
        "body": (
            "Python caps the recursion stack at **1000 calls by default** to "
            "protect against runaway recursion. If you need more (e.g. a deep "
            "tree traversal) you can lift the ceiling with "
            "`sys.setrecursionlimit(5000)` — but ask first whether an iterative "
            "rewrite would be clearer. Tail-call optimization is **not** done "
            "by CPython, so a deeply-recursive solution always costs stack "
            "frames even when logically equivalent to a loop."
        ),
    },
    "lectures/13-oop.ipynb": {
        "title": "Looking ahead: `@dataclass`",
        "body": (
            "For plain record-like classes — where `__init__` just stores "
            "arguments as attributes and `__repr__` just prints them — the "
            "`@dataclass` decorator writes both for you:\n\n"
            "```python\n"
            "from dataclasses import dataclass\n\n"
            "@dataclass\n"
            "class Point:\n"
            "    x: float\n"
            "    y: float\n"
            "```\n\n"
            "That single declaration generates `__init__`, `__repr__`, and "
            "`__eq__` automatically. Use regular classes when you need "
            "custom behaviour in those methods; reach for `@dataclass` when "
            "you just want a container."
        ),
    },
    "lectures/15-pandas.ipynb": {
        "title": "Looking ahead: PyArrow dtype backend",
        "body": (
            "Since pandas 2.0 you can back DataFrames with **Apache Arrow** "
            "instead of NumPy:\n\n"
            "```python\n"
            "df = pd.read_csv('file.csv', dtype_backend='pyarrow')\n"
            "```\n\n"
            "Arrow brings true nullability (no more `NaN` promoting ints to "
            "floats), faster string columns, and interoperability with the "
            "wider Arrow / Parquet / DuckDB ecosystem. The API surface is the "
            "same as the NumPy backend; a drop-in experiment is usually a "
            "one-line change."
        ),
    },
    "supplements/lab-prerequisites.ipynb": {
        "title": "Modern alternative: `uv`",
        "body": (
            "The install flow above uses Anaconda / `conda`. Since 2024 a "
            "faster, lighter alternative has taken hold in the Python "
            "community: **`uv`** (from Astral). It's a single binary that "
            "replaces `pip`, `virtualenv`, `pip-tools`, and even manages "
            "Python interpreter installs.\n\n"
            "```bash\n"
            "# Install uv (one-time):\n"
            "curl -LsSf https://astral.sh/uv/install.sh | sh    # macOS / Linux\n"
            "# or on Windows (PowerShell):\n"
            "# powershell -c \"irm https://astral.sh/uv/install.ps1 | iex\"\n\n"
            "# Create an environment for this course:\n"
            "uv venv --python 3.13\n"
            "uv pip install numpy pandas matplotlib jupyter\n"
            "```\n\n"
            "If `conda` already works for you, stick with it. If you're "
            "starting fresh or Anaconda feels heavy, `uv` is worth trying."
        ),
    },
}


def main() -> None:
    added = 0
    for rel, spec in SIDEBARS.items():
        path = ROOT / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        # idempotent: skip if marker already present
        if any(
            MARKER in ("".join(c["source"]) if isinstance(c["source"], list) else c["source"])
            for c in data["cells"]
            if c["cell_type"] == "markdown"
        ):
            print(f"skip   {rel} (sidebar already present)")
            continue
        # insert near the end but before the final "end of lecture" cell if any
        cells = data["cells"]
        insert_at = len(cells)
        for i in range(len(cells) - 1, -1, -1):
            c = cells[i]
            if c["cell_type"] != "markdown":
                continue
            text = "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
            if "Key takeaways" in text or "banner-end" in text:
                insert_at = i
                break
        cells.insert(insert_at, sidebar_cell(spec["title"], spec["body"]))
        path.write_text(
            json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"added  {rel} — {spec['title']}")
        added += 1
    print(f"done — {added} sidebars added")


if __name__ == "__main__":
    main()

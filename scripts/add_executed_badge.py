"""Inject an 'all outputs are real' reproducibility badge near the top
of every lecture and supplement notebook.

Positions the badge as a new markdown cell right after the first cell
that contains an H1 heading, so it sits between the lecture title and
the lecture-intro paragraph. Idempotent via `executed-badge-v1`
sentinel; re-runs are safe and skip already-marked notebooks.
"""
from __future__ import annotations
import nbformat
import re
import uuid
from pathlib import Path

SENTINEL = "executed-badge-v1"
BADGE_HTML = f"""<!-- {SENTINEL} -->
<div class="executed-badge" title="Every number, plot, and DataFrame on this page is the direct output of the code above it.">
  <span class="eb-dot" aria-hidden="true">●</span>
  <span class="eb-text">All outputs below are real</span>
  <a class="eb-link" href="https://github.com/AIRINA-Labs/python-for-science#readme">clone the repo &rarr;</a>
</div>
"""

ROOT = Path(__file__).resolve().parent.parent


def cell_text(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def process(nb_path: Path) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    for c in nb.cells:
        if SENTINEL in cell_text(c):
            return "unchanged"
    h1_index = None
    for i, c in enumerate(nb.cells):
        if c.cell_type == "markdown" and re.search(r"^#\s+", cell_text(c), re.MULTILINE):
            h1_index = i
            break
    if h1_index is None:
        return "no-h1-skip"
    new_cell = nbformat.v4.new_markdown_cell(source=BADGE_HTML)
    new_cell["id"] = uuid.uuid4().hex[:12]
    nb.cells.insert(h1_index + 1, new_cell)
    nbformat.write(nb, nb_path)
    return "inserted"


def main() -> int:
    results: dict[str, str] = {}
    for folder in ("lectures", "supplements"):
        for p in sorted((ROOT / folder).glob("*.ipynb")):
            results[p.name] = process(p)
            print(f"{p.name:32s} {results[p.name]}")
    bad = [k for k, v in results.items() if v == "no-h1-skip"]
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())

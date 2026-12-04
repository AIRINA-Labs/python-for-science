"""Audit every code cell for documentation.

Flag cells with >= 8 non-blank code lines, zero comment lines, no
docstring on any def/class. Reports per-notebook counts + offending
cell snippets so we know where to add comments.
"""
from __future__ import annotations
import ast
import json
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parent.parent
MIN_LINES = 8


def is_magic_cell(src: str) -> bool:
    first = next((ln for ln in src.splitlines() if ln.strip()), "")
    return first.lstrip().startswith(("!", "%", "%%"))


def cell_has_doc(src: str) -> bool:
    lines = src.splitlines()
    comments = [ln for ln in lines if ln.lstrip().startswith("#")]
    if comments:
        return True
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return True   # don't flag syntactically invalid code, too noisy
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node):
                return True
    return False


def audit_notebook(path: pathlib.Path) -> list[tuple[int, int, str]]:
    nb = json.loads(path.read_text(encoding="utf-8"))
    flagged = []
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        if is_magic_cell(src):
            continue
        code_lines = [ln for ln in src.splitlines() if ln.strip()]
        if len(code_lines) < MIN_LINES:
            continue
        if cell_has_doc(src):
            continue
        first = next((ln for ln in src.splitlines() if ln.strip()), "")
        flagged.append((i, len(code_lines), first[:120]))
    return flagged


def main() -> None:
    total_flagged = 0
    totals = {"flagged": 0, "clean": 0}
    for p in (sorted((ROOT / "lectures").glob("*.ipynb"))
              + sorted((ROOT / "supplements").glob("*.ipynb"))):
        flagged = audit_notebook(p)
        if flagged:
            print(f"\n=== {p.relative_to(ROOT)} ({len(flagged)} flagged) ===")
            for idx, n, snip in flagged:
                print(f"  cell {idx:3d}  ({n:2d} lines): {snip}")
            total_flagged += len(flagged)
        totals["flagged"] += len(flagged)

    print(f"\n----- summary -----")
    print(f"total flagged (long + undocumented) code cells: {totals['flagged']}")


if __name__ == "__main__":
    main()

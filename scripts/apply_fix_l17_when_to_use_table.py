"""Fix L17 cell 32 'When to use which format' markdown table collapsed to one line.

Same bug family as L17 cell 8 JSON type mapping : the table was written
without newlines between header / separator / data rows, so markdown
rendered it as a paragraph with pipes instead of a 4x5 table.

Idempotent via sentinel `fix-l17-when-to-use-table-v1`.
"""
from __future__ import annotations
import nbformat
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "fix-l17-when-to-use-table-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


FIXED = """**When to use which format:**

| Format | Best For | Comments? | Human-Friendly? |
|--------|----------|-----------|-----------------|
| **JSON** | API data, data exchange | No | Medium |
| **CSV** | Tabular data, spreadsheets | No | Yes |
| **YAML** | Config files, CI/CD | Yes | Very |
| **TOML** | Python project config | Yes | Very |"""


def main() -> int:
    nb_path = ROOT / "lectures" / "17-data-apis.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if SENTINEL in nb.metadata.get("pypro_passes", []):
        print("L17 'When to use' table: unchanged")
        return 0
    found = False
    for c in nb.cells:
        if c["cell_type"] != "markdown":
            continue
        src = cell_src(c)
        if (src.startswith("**When to use which format:**")
            and "|--------|----------|" in src
            and "\n" not in src[:50]):
            c["source"] = FIXED
            found = True
            break
    if found:
        passes = list(nb.metadata.get("pypro_passes", []))
        passes.append(SENTINEL)
        nb.metadata["pypro_passes"] = passes
        nbformat.write(nb, nb_path)
        print("L17 'When to use' table: rewritten with proper newlines (5x4 markdown table)")
    else:
        print("L17 'When to use' collapsed table not found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

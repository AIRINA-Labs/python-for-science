"""Remove the end-of-lecture 'banner-end' footer cell from every notebook.

The banner-end cell at the bottom of each lecture carries:
  - 🏁 End of Lecture N — <title>
  - PyPro-SCiDaS motto line
  - Course progress line (N of 18 complete)
  - © copyright + licence

All of it duplicates navigation the sidebar + Quarto breadcrumb +
page footer already provide. Strip it to reduce visual noise and
let the closing-bridge banner (added in editorial Batch 1) be the
actual end-of-lecture content.

Idempotent: a cell is only removed if its source matches the
banner-end signature. Re-running on a notebook that already has the
cell removed is a no-op.
"""
from __future__ import annotations
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNER_SIG = "banner-end"


def cell_text(cell: dict) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def process(path: pathlib.Path) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    kept, removed = [], 0
    for cell in nb["cells"]:
        if cell["cell_type"] == "markdown" and BANNER_SIG in cell_text(cell):
            removed += 1
            continue
        kept.append(cell)
    if removed:
        nb["cells"] = kept
        path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return removed


def main() -> None:
    total = 0
    for p in (sorted((ROOT / "lectures").glob("*.ipynb"))
              + sorted((ROOT / "supplements").glob("*.ipynb"))):
        n = process(p)
        if n:
            print(f"{p.relative_to(ROOT)}: {n} cell(s) removed")
            total += n
    print(f"\ndone — {total} end-banner cells stripped")


if __name__ == "__main__":
    main()

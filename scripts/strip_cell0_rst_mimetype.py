"""Strip raw_mimetype=text/restructuredtext from cell 0 of every notebook.

Context: Quarto 1.8.x escapes raw <div> banners in notebook markdown cells when
cell 0 is a raw cell whose metadata declares text/restructuredtext. Dropping
that single metadata key lets Quarto treat cell 0 as native YAML frontmatter,
and lets the markdown cells below pass raw HTML through again.

Usage:
    python scripts/strip_cell0_rst_mimetype.py --dry-run
    python scripts/strip_cell0_rst_mimetype.py --apply
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET_DIRS = ["lectures", "supplements"]
BAD_MIMETYPE = "text/restructuredtext"


def process(path: Path, apply: bool) -> tuple[bool, str]:
    with path.open("r", encoding="utf-8") as f:
        nb = json.load(f)

    cells = nb.get("cells", [])
    if not cells:
        return False, "no cells"

    c0 = cells[0]
    if c0.get("cell_type") != "raw":
        return False, f"cell 0 is {c0.get('cell_type')!r}, skip"

    meta = c0.get("metadata", {})
    mimetype = meta.get("raw_mimetype")
    if mimetype != BAD_MIMETYPE:
        return False, f"raw_mimetype={mimetype!r}, skip"

    del meta["raw_mimetype"]

    if apply:
        with path.open("w", encoding="utf-8", newline="\n") as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
            f.write("\n")
        return True, "stripped"
    return True, "would strip"


def main() -> int:
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--apply", action="store_true")
    args = p.parse_args()

    touched = 0
    skipped = 0
    for d in TARGET_DIRS:
        for nb_path in sorted((ROOT / d).glob("*.ipynb")):
            changed, msg = process(nb_path, apply=args.apply)
            marker = "✎" if changed else "·"
            print(f"  {marker} {nb_path.relative_to(ROOT)}  —  {msg}")
            if changed:
                touched += 1
            else:
                skipped += 1

    print()
    print(f"touched: {touched}   skipped: {skipped}")
    print("mode:", "APPLY" if args.apply else "DRY-RUN")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Fix : move the LEGB cells inserted by passe 3.4 to the correct position
(before the real Key takeaways section, not inside the TOC).

Idempotent via sentinel `passe-3-4-legb-fix-v1`.
"""
from __future__ import annotations
import nbformat
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-4-legb-fix-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def main() -> int:
    nb_path = ROOT / "lectures" / "07-functions.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if SENTINEL in nb.metadata.get("pypro_passes", []):
        print("L07 LEGB already repositioned — unchanged")
        return 0

    # Find the LEGB cells (the 3 markdown + 1 code I inserted)
    legb_indices = []
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        if "LEGB" in s and "Name resolution" in s:
            legb_indices.append(i)
        elif "nonlocal x" in s and "inner_nonlocal" in s:
            legb_indices.append(i)
        elif "Use `nonlocal` when you have a genuine closure" in s:
            legb_indices.append(i)
    if not legb_indices:
        print("L07: no LEGB cells found, nothing to move")
        return 1

    # They should be contiguous
    legb_indices.sort()
    print(f"L07: found LEGB cells at positions {legb_indices}")

    # Pop them
    legb_cells = []
    for i in reversed(legb_indices):
        legb_cells.insert(0, nb.cells.pop(i))

    # Find real Key takeaways anchor
    target_idx = -1
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        if '<a id="key-takeaways">' in s or s.startswith("# Key takeaways") or s.startswith("## Key takeaways"):
            target_idx = i
            break
    if target_idx < 0:
        # Fallback : just before last 3 cells
        target_idx = max(1, len(nb.cells) - 3)
        print(f"L07: key-takeaways anchor not found, falling back to pos {target_idx}")
    else:
        print(f"L07: key-takeaways anchor at pos {target_idx}")

    # Insert LEGB cells just before the key-takeaways
    for idx, nc in enumerate(legb_cells):
        nb.cells.insert(target_idx + idx, nc)
    print(f"L07: re-inserted {len(legb_cells)} LEGB cells at pos {target_idx}")

    # Mark sentinel
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes

    nbformat.write(nb, nb_path)
    print("L07: written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

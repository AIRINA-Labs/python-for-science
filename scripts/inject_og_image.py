"""Inject `image: ../assets/og/lec-NN.png` into each lecture notebook's YAML.

Idempotent via a `# og-image-v1` sentinel in the raw-cell frontmatter.
Re-runnable: safely overwrites the image value if the sentinel is present.
"""
from __future__ import annotations
import nbformat
import re
from pathlib import Path

SENTINEL = "# og-image-v1"
ROOT = Path(__file__).resolve().parent.parent
LECTURES = ROOT / "lectures"


def cell_text(cell) -> str:
    return cell.source if isinstance(cell.source, str) else "".join(cell.source)


def process(nb_path: Path) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    if not nb.cells or nb.cells[0].cell_type != "raw":
        return "no-raw-cell"
    first = nb.cells[0]
    text = cell_text(first)
    if not text.startswith("---"):
        return "no-yaml"

    m = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return "no-closing-yaml"
    body = m.group(1)
    tail = text[m.end():]

    stem = nb_path.stem               # "10-numpy-1"
    num = stem.split("-", 1)[0]       # "10"
    image_line = f"image: ../assets/og/lec-{num}.png"

    lines = body.splitlines()
    # 1. ensure sentinel is present exactly once
    if SENTINEL not in lines:
        # insert after any leading comment block
        insert_at = 0
        for i, ln in enumerate(lines):
            if ln.startswith("#"):
                insert_at = i + 1
            else:
                break
        lines.insert(insert_at, SENTINEL)

    # 2. normalize image: — remove any existing image lines, add exactly one
    lines = [ln for ln in lines if not ln.startswith("image:")]
    lines.append(image_line)

    new_body = "\n".join(lines)

    new_source = f"---\n{new_body}\n---{tail}"
    if new_source == text:
        return "unchanged"
    first.source = new_source
    nbformat.write(nb, nb_path)
    return "updated"


def main() -> int:
    results = {}
    for p in sorted(LECTURES.glob("*.ipynb")):
        results[p.name] = process(p)
        print(f"{p.name:28s} {results[p.name]}")
    return 0 if all(r in ("updated", "unchanged") for r in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

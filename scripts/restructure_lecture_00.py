"""Insert H2 section breaks into lecture 00 (The Shell).

The lecture is 38 cells but had no H2 headings, so the right-rail TOC
degenerated to a single entry. We add 6 top-level section markers at
natural topic boundaries. Content unchanged — only new markdown cells
inserted.

Idempotent: if an H2 marker with the target id already exists at the
target position, the insert is skipped.
"""
import json
import pathlib

PATH = pathlib.Path(__file__).resolve().parent.parent / "lectures" / "00-shell.ipynb"

# (insert-before-cell-index-in-original-nb, heading text, anchor id)
# Order matters: we walk from the end so the earlier indices stay valid.
BREAKS = [
    (3,  "What is Linux?",           "what-is-linux"),
    (7,  "Basic shell commands",     "basic-shell-commands"),
    (10, "Navigating the filesystem","navigating-the-filesystem"),
    (14, "Wildcards and globbing",   "wildcards-and-globbing"),
    (24, "File operations",          "file-operations"),
    (33, "Searching: grep and find", "searching-grep-find"),
]

MARKER = "h2-section-break-v1"


def make_cell(text: str, anchor: str) -> dict:
    src = f'<!-- {MARKER} -->\n## {text} {{#{anchor}}}\n'
    return {
        "cell_type": "markdown",
        "metadata": {"tags": ["h2-break"]},
        "source": src.splitlines(keepends=True),
    }


def already_has(cells: list, anchor: str) -> bool:
    for c in cells:
        if c["cell_type"] != "markdown":
            continue
        src = "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
        if f"#{anchor}" in src and f"## " in src:
            return True
    return False


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    cells = data["cells"]
    # walk from last to first so earlier indices remain valid
    inserted = 0
    for idx, title, anchor in sorted(BREAKS, key=lambda x: -x[0]):
        if already_has(cells, anchor):
            print(f"skip   #{anchor} (already present)")
            continue
        cells.insert(idx, make_cell(title, anchor))
        inserted += 1
        print(f"insert #{anchor} before cell[{idx}] — ## {title}")
    if inserted:
        PATH.write_text(
            json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    print(f"done — {inserted} H2 markers inserted")


if __name__ == "__main__":
    main()

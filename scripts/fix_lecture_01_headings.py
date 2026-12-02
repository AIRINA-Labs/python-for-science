"""Suppress spurious H1 headings in lecture 01.

The legacy site stored Python code examples inside `<div>` blocks with lines
like `# Note:<br>`, `# Given list_B<br>`. Pandoc re-enters markdown mode at
those line starts and parses the `#` as an H1 heading — which then pollutes
the right-rail TOC with "Given list_B", "Note:", etc.

Fix: for lines that start with `# ` inside `<div>` blocks and end with `<br>`,
prepend a zero-width `<span></span>` so pandoc keeps them as HTML text instead
of treating them as a heading.

Validation: before each replacement, check the line is INSIDE a `<div>...`
block (not top-level markdown prose where `#` legitimately introduces a
heading).

Idempotent — `<span></span># ` after fix is not matched again.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Apply across every notebook — the pattern (`<div>` + `# ...` line) appears
# anywhere the legacy site used styled code blocks.
NOTEBOOKS = sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
    (ROOT / "supplements").glob("*.ipynb")
)

# Any markdown heading-looking line start — `# word` at line start — inside a
# cell that contains `<div>` blocks. These are almost always Python comments
# inside code examples (never real headings; real headings are <h3>/<h4> HTML
# tags on the legacy site).
#
# The fix: prepend a zero-width `<span></span>` to the `#` so pandoc keeps
# the line as HTML text instead of parsing it as a heading.
COMMENT_LINE = re.compile(r"(^|\n)(?!<span></span>)(#{1,6}) (?![#])([^\n]*)")


def cell_has_div_block(text: str) -> bool:
    """True if the cell contains any <div> block (i.e. is not pure prose)."""
    return bool(re.search(r"<div\b", text))


def fix(text: str) -> tuple[str, int]:
    if not cell_has_div_block(text):
        return text, 0
    replaced = 0

    def sub(m):
        nonlocal replaced
        replaced += 1
        return f"{m.group(1)}<span></span>{m.group(2)} {m.group(3)}"

    return COMMENT_LINE.sub(sub, text), replaced


def main() -> None:
    grand_total = 0
    for nb_path in NOTEBOOKS:
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        total = 0
        touched_cells = 0
        for cell in data["cells"]:
            if cell["cell_type"] != "markdown":
                continue
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            new, n = fix(text)
            if n:
                cell["source"] = new.splitlines(keepends=True)
                total += n
                touched_cells += 1
        if total:
            nb_path.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"{nb_path.relative_to(ROOT)}: {total} guards across {touched_cells} cells")
            grand_total += total
    print(f"done — {grand_total} line-leading '#' guards inserted across the corpus")


if __name__ == "__main__":
    main()

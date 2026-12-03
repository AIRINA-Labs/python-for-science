"""Strip hard-coded `N.` section numbers from H2–H4 section headings across
the corpus.

Problem: the lecture headings carry numbers like `<h3>1. JSON — JavaScript
Object Notation</h3>`. Quarto's auto-generated TOC then adds its own `<ol>`
numbering around each entry, so the student sees `1. ● 1. JSON` — three
visual markers for what should be one section.

Fix: remove the leading `N.` from H2–H4 (and `###` / `####` markdown).
Keep H1 titles alone (they say 'Lecture 0 — The Shell' etc., meaningful).

Skipping:
  - Content with `N.N.` (hierarchical — likely deliberate)
  - H3 that reads `X.Y Title` with a decimal (section.subsection)
  - Any heading inside a `banner-course-header` / `banner-end` block
  - Any heading whose number is part of a word (e.g., 'Day 1' or 'Lab 0')

Idempotent — once stripped, the pattern won't re-match.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# match <h2|h3|h4 ...>  optional leading emoji/whitespace, then N. or N.N
# followed by a Capital-letter word. Capture the suffix.
HTML_HEADING = re.compile(
    r"(<h([234])[^>]*>\s*(?:<b[^>]*>\s*)?[^\w<]{0,8})"  # opening + optional emoji/space
    r"(\d+\.)\s+"                                       # the number to strip
    r"(?=[A-Z])",                                       # must be followed by Cap letter
    re.IGNORECASE,
)

# match markdown headings: `### 1. Title` or `## 1. Title`
# NOT `#### 1.1 Title` (keep hierarchical numbering)
MD_HEADING = re.compile(
    r"^(#{2,4}\s+)(\d+\.)\s+(?=[A-Z])",
    re.MULTILINE,
)


def _cell_text(c: dict) -> str:
    s = c.get("source", [])
    return "".join(s) if isinstance(s, list) else s


def process(path: pathlib.Path) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        text = _cell_text(cell)
        # skip cells inside a course-header or end banner
        if "banner-course-header" in text or "banner-end" in text:
            continue
        new = HTML_HEADING.sub(r"\1", text)
        new = MD_HEADING.sub(r"\1", new)
        if new != text:
            cell["source"] = new.splitlines(keepends=True)
            changed += 1
    if changed:
        path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def main() -> None:
    total = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        n = process(p)
        if n:
            print(f"{p.relative_to(ROOT)}: stripped numbers from {n} heading(s)")
            total += n
    print(f"done — {total} headings de-numbered")


if __name__ == "__main__":
    main()

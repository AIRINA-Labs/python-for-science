"""Strip the leading `N.` or `N.N` inside `<nav class="toc-block">` <a> text.

The nested TOC now gets its numbers from CSS counters; the inline numbers
in the link text would double them up. Keep leading emojis (💨 📖 ⚙️ etc.)
but drop the `1. ` or `1.1 ` that follows.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Match <a href="#..."> TEXT </a> inside a toc-block nav.
# For now we'll target any <a href="#..."> inside a cell that contains
# "toc-block" — conservative and effective.
LINK_IN_TOC = re.compile(
    r'(<a\s+href="#[^"]+">)([^<]+)(</a>)'
)

# Strip the N.N or N. prefix (after an optional emoji / leading whitespace).
# Keeps everything after the number intact.
NUM_PREFIX = re.compile(
    r"^(\s*[\U0001F000-\U0001FFFF☀-➿⚙⚠]?\s*)"   # optional single-char emoji
    r"(\d+(?:\.\d+)*)\s*\.?\s+"                     # the number to strip
    r"(?=\S)"
)


def clean_text(link_text: str) -> str:
    return NUM_PREFIX.sub(r"\1", link_text)


def process(path: pathlib.Path) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        s = cell.get("source", [])
        text = "".join(s) if isinstance(s, list) else s
        if "toc-block" not in text:
            continue

        def inner_sub(m):
            opening = m.group(1)
            link_text = m.group(2)
            closing = m.group(3)
            new = clean_text(link_text)
            return opening + new + closing

        new = LINK_IN_TOC.sub(inner_sub, text)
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
            print(f"{p.relative_to(ROOT)}: cleaned {n} cell(s)")
            total += n
    print(f"done — {total} cells cleaned")


if __name__ == "__main__":
    main()

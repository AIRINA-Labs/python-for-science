"""Downgrade <h3 class="learn-heading"> to <p class="learn-heading">.

Lighthouse (and axe) flag the learn-block as a heading-order violation because
the h3 "What you’ll learn" / "Key takeaways" appears directly after the lecture
H1 with no intervening H2. The visual styling doesn't require an h3 — it reads
as a mono-case eyebrow, not as a section heading. Downgrade to <p> to clear
the a11y check without losing any visual.

Idempotent — rewriting a cell that already has the <p> form is a no-op.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

LEARN_H3 = re.compile(
    r'<h3\s+class="learn-heading"[^>]*>([^<]+)</h3>',
    re.IGNORECASE,
)


def process(nb_path: pathlib.Path) -> int:
    data = json.loads(nb_path.read_text(encoding="utf-8"))
    changed = 0
    for cell in data["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        if 'class="learn-heading"' not in text or "<h3" not in text:
            continue
        new = LEARN_H3.sub(r'<p class="learn-heading">\1</p>', text)
        if new != text:
            cell["source"] = new.splitlines(keepends=True)
            changed += 1
    if changed:
        nb_path.write_text(
            json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def main() -> None:
    total = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        n = process(p)
        if n:
            print(f"{p.relative_to(ROOT)}: {n} learn-heading h3 -> p")
            total += n
    print(f"done — {total} cells updated")


if __name__ == "__main__":
    main()

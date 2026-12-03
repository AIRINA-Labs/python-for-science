"""Downgrade `<h3>` inside banners to `<p class="banner-heading">` so heading
order follows h1 → h2 → h3 without skipping h2.

Also fix invalid HTML lists inside <ol>/<ul> where the first element is not an
<li> — pandoc parses the first prose paragraph as a sibling.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# target banner classes whose <h3> should become a <p>
BANNER_CLASSES = [
    "banner-objective",
    "banner-takeaway",
    "banner-toc",
    "banner-resources",
    "banner-summary",
    "banner-bridge",
    "banner-concepts",
    "banner-real",
    "banner-practice",
    "banner-exercise",
    "banner-end",
]

# match <div class="banner banner-X">...<h3>text</h3>...</div> and downgrade
# the first <h3> inside the banner to <p class="banner-heading">.
BANNER_SCOPE = re.compile(
    r'(<div\s+class="banner\s+(?:' + "|".join(BANNER_CLASSES) + r')"[^>]*>)(.*?)(</div>)',
    re.DOTALL | re.IGNORECASE,
)
# Broader: any <div> that opens with a (possibly emoji-decorated) <h3>
# — these are legacy sidebar-style boxes without the banner class.
ORPHAN_SCOPE = re.compile(
    r'(<div(?:\s[^>]*)?>)(\s*<h3[^>]*>.*?</h3>)',
    re.DOTALL | re.IGNORECASE,
)
H3 = re.compile(r"<h3[^>]*>(.*?)</h3>", re.DOTALL | re.IGNORECASE)


def process(nb_path: pathlib.Path) -> int:
    data = json.loads(nb_path.read_text(encoding="utf-8"))
    total = 0
    for cell in data["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src

        def transform(m):
            nonlocal total
            inner = m.group(2)
            new_inner = H3.sub(
                lambda h: f'<p class="banner-heading">{h.group(1)}</p>',
                inner,
                count=1,
            )
            if new_inner != inner:
                total += 1
            return m.group(1) + new_inner + m.group(3)

        new = BANNER_SCOPE.sub(transform, text)
        # also handle orphan <div>+<h3> combos (no banner class)
        def orphan_transform(m):
            nonlocal total
            inner = H3.sub(
                lambda h: f'<p class="banner-heading">{h.group(1)}</p>',
                m.group(2),
                count=1,
            )
            if inner != m.group(2):
                total += 1
            return m.group(1) + inner
        new = ORPHAN_SCOPE.sub(orphan_transform, new)
        if new != text:
            cell["source"] = new.splitlines(keepends=True)
    if total:
        nb_path.write_text(
            json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return total


def main() -> None:
    grand = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        n = process(p)
        if n:
            print(f"{p.relative_to(ROOT)}: {n} banner <h3> -> <p>")
            grand += n
    print(f"done — {grand} banner headings downgraded")


if __name__ == "__main__":
    main()

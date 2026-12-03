"""Strip the leading `N. ` from hand-rolled TOC entries.

Every `<li><a href="#anchor">N. ● N. Title</a></li>` currently renders with a
double number — the outer `N.` (unused visual marker, redundant with the
heading's own `N.`). We drop the outer number.

Also catches: `N. ● 🎯 Title` where the TOC had a number before the emoji,
and some entries use `N. ▸ Title` (play arrow). The pattern is always:
  <a href="#...">  <leading N. with dot and space>  <emoji / bullet marker>  <rest>
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Inside <a>...</a>: strip the leading `N. ` (one-or-two digits + dot + space)
# that appears right after the opening tag, before any emoji/bullet.
TOC_LINK = re.compile(
    r'(<a\s[^>]*href="#[^"]+"[^>]*>)\s*(\d{1,2}\.)\s+(?=[●▸🎯📂📑🔧🧠🎮🚀🌍🧾🔗🧩⚙🔍🔹🏠🏁📝📄])',
    re.IGNORECASE,
)


def process(path: pathlib.Path) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    total = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        s = cell.get("source", [])
        text = "".join(s) if isinstance(s, list) else s
        new, n = TOC_LINK.subn(r"\1", text)
        if n:
            cell["source"] = new.splitlines(keepends=True)
            total += n
    if total:
        path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return total


def main() -> None:
    grand = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        n = process(p)
        if n:
            print(f"{p.relative_to(ROOT)}: dropped outer N. on {n} TOC entries")
            grand += n
    print(f"done — {grand} double-numbered TOC entries fixed")


if __name__ == "__main__":
    main()

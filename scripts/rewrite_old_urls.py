"""One-shot rewrite of old-site absolute URLs to Quarto-relative paths.

Run once at migration time. Converts:
    https://ai-technipreneurs.github.io/python_website/notebooks/index.html
      -> ../index.html
    https://ai-technipreneurs.github.io/python_website/notebooks/NN-slug.html
      -> NN-slug.html
"""
import re
import pathlib

BASE = "https://ai-technipreneurs.github.io/python_website/notebooks/"
INDEX_REPL = "../index.html"
HTML_PATTERN = re.compile(re.escape(BASE) + r"([0-9A-Za-z_\-]+\.html)")


def rewrite(text: str) -> str:
    text = text.replace(BASE + "index.html", INDEX_REPL)
    text = HTML_PATTERN.sub(r"\1", text)
    return text


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    touched = 0
    for nb in sorted((root / "lectures").glob("*.ipynb")):
        raw = nb.read_text(encoding="utf-8")
        if BASE not in raw:
            continue
        new = rewrite(raw)
        if new != raw:
            nb.write_text(new, encoding="utf-8")
            touched += 1
            print(f"rewrote {nb.relative_to(root)}")
    print(f"done — {touched} files rewritten")


if __name__ == "__main__":
    main()

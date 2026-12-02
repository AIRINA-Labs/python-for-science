"""Convert every standalone `---` thematic break into `***` across markdown cells.

Pandoc / Quarto treat any `---<ws>\n...<non-YAML>\n---` block anywhere in a
document as an implicit YAML metadata block. When the content between the
markers is HTML (as in these notebooks), the YAML parser errors out. The
Jupyter Book v1 build silently tolerated this.

`***` is the standard markdown thematic break and is never interpreted as YAML.

A line is considered a standalone `---` if, after stripping, it equals `---`.
One-shot migration helper — safe to re-run (idempotent).
"""
import json
import pathlib


def rewrite_text(text: str) -> str:
    lines = text.splitlines(keepends=True)
    out = []
    for line in lines:
        core = line.rstrip("\r\n")
        if core.strip() == "---":
            out.append("***" + line[len(core):])
        else:
            out.append(line)
    return "".join(out)


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    touched = 0
    for nb in sorted((root / "lectures").glob("*.ipynb")):
        data = json.loads(nb.read_text(encoding="utf-8"))
        changed = False
        for cell in data["cells"]:
            if cell["cell_type"] != "markdown":
                continue
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            new = rewrite_text(text)
            if new != text:
                cell["source"] = new.splitlines(keepends=True)
                changed = True
        if changed:
            nb.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            touched += 1
            print(f"fixed {nb.relative_to(root)}")
    print(f"done — {touched} notebooks updated")


if __name__ == "__main__":
    main()

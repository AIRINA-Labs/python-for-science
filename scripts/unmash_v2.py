"""Second attempt at restoring newlines in notebook code cells.

The legacy site shipped several lecture notebooks whose code cells had their
newlines silently stripped during an earlier conversion. The content is intact
but mashed onto a single line with the original indent levels preserved as
runs of 4+ spaces (and sometimes merged with no whitespace at all).

This unmasher:
  1. Inserts a newline before each "logical line start" token that is
     preceded by content and ≥ 1 space.
  2. Re-indents the resulting lines by counting the leading spaces that
     were present in the mashed input.
  3. Runs the result through `ast.parse` and only writes it back if it
     parses. Cells that still don't parse are left alone — manual fix.

Tested on lectures/16 and lectures/17.
"""
import ast
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# tokens that start a new logical statement at the beginning of a line
STATEMENT_STARTS = [
    r"def\s",
    r"class\s",
    r"import\s",
    r"from\s",
    r"@[A-Za-z_]",
    r"return(?:\s|$)",
    r"raise(?:\s|$)",
    r"yield(?:\s|$)",
    r"print\s*\(",
    r"with\s",
    r"for\s",
    r"while\s",
    r"if\s",
    r"elif\s",
    r"else\s*:",
    r"try\s*:",
    r"except\b",
    r"finally\s*:",
    r"break\b",
    r"continue\b",
    r"pass\b",
    r"#\s",
    r"[A-Za-z_][A-Za-z0-9_]*\s*=\s*(?!=)",
]
STMT_RE = re.compile("(?:" + "|".join(STATEMENT_STARTS) + ")")

# split boundary: content-ish char, then 1+ spaces, then a statement start
BOUNDARY = re.compile(
    r"(?<=[A-Za-z0-9_)\]\}\"\'])(\s+)(?="
    + "|".join(STATEMENT_STARTS)
    + ")"
)
# also split :\s+  (colon ending a header + indented body)
COLON_RE = re.compile(r"(:)\s{2,}(?=[A-Za-z@#\"\'])")
DOCSTRING_RE = re.compile(r"(\"\"\"[^\"]*\"\"\")\s{2,}(?=[A-Za-z@])")


def smart_split(text: str) -> str:
    text = COLON_RE.sub(r"\1\n    ", text)
    text = DOCSTRING_RE.sub(r"\1\n    ", text)

    def sub(m):
        ws = m.group(1)
        # preserve indent: pick nearest 4-multiple below the ws length
        indent_spaces = (len(ws) // 4) * 4
        return "\n" + " " * indent_spaces
    text = BOUNDARY.sub(sub, text)
    # collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def unmash(text: str) -> str | None:
    if "\n" in text.rstrip("\n"):
        return None
    if len(text) < 100:
        return None
    candidate = smart_split(text)
    if candidate == text:
        return None
    # verify it parses
    try:
        ast.parse(candidate)
        return candidate
    except (SyntaxError, IndentationError):
        return None


def main() -> None:
    for nb_path in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        changed = False
        fixed = 0
        unchanged_mashed = 0
        for cell in data["cells"]:
            if cell["cell_type"] != "code":
                continue
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            if "\n" in text.rstrip("\n") or len(text) < 100:
                continue
            # cell is mashed
            new = unmash(text)
            if new is not None:
                cell["source"] = new.splitlines(keepends=True)
                changed = True
                fixed += 1
                # clear outputs since code changed
                cell["outputs"] = []
                cell["execution_count"] = None
            else:
                unchanged_mashed += 1
        if changed:
            nb_path.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            print(f"{nb_path.relative_to(ROOT)}: fixed {fixed}, remaining {unchanged_mashed}")


if __name__ == "__main__":
    main()

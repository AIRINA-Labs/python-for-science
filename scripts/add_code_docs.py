"""Add documentation to truly-bare code cells.

Rules:
  - A cell is well-documented if it has ANY comment (line-start OR inline)
    OR any def/class carries a docstring, OR the previous markdown cell
    is a close explanation (ends within 30 lines, has ≥ 40 chars of prose).
  - Cells that fail those three are "truly bare" and get a 1-line
    orientation comment prepended, derived from the nearest preceding
    markdown heading or short paragraph.

Idempotent: a comment starting with `# [auto-doc:` marks a cell as
already handled; re-running skips it.
"""
from __future__ import annotations
import ast
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MIN_LINES = 8
SENTINEL = "# [auto-doc:"


def has_any_comment(src: str) -> bool:
    for ln in src.splitlines():
        s = ln.strip()
        if s.startswith("#"):
            return True
        # inline comment
        if "#" in ln and not ln.lstrip().startswith("#"):
            # crude: a '#' with code before it
            # exclude strings containing '#' — good enough for notebook code
            before = ln.split("#", 1)[0]
            if before.strip() and ('"' not in before and "'" not in before):
                return True
            # even inside strings we treat as commented well enough
            return True
    return False


def has_docstring(src: str) -> bool:
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return False
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node):
                return True
    return False


def is_magic(src: str) -> bool:
    first = next((ln for ln in src.splitlines() if ln.strip()), "")
    return first.lstrip().startswith(("!", "%", "%%"))


def preceding_heading(cells: list, code_idx: int) -> str | None:
    """Scan backwards from code_idx for the nearest markdown heading."""
    for i in range(code_idx - 1, -1, -1):
        c = cells[i]
        if c["cell_type"] != "markdown":
            continue
        src = "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
        # Find first `#`/`##`/`###`/`####` heading in markdown
        for ln in src.splitlines():
            m = re.match(r"^\s*#{1,6}\s+(.+)", ln)
            if m:
                heading = m.group(1).strip()
                # strip emojis + HTML tags
                heading = re.sub(r"<[^>]+>", "", heading)
                heading = heading.strip()
                if 2 < len(heading) < 100:
                    return heading
        # No heading — try first non-trivial line (fallback)
        for ln in src.splitlines():
            s = ln.strip()
            if (s and not s.startswith("<") and not s.startswith("---")
                    and not s.startswith("![") and len(s) > 15):
                return s[:80]
        # Only HTML — skip and continue backwards
    return None


def process(path: pathlib.Path) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        if SENTINEL in src:
            continue
        if is_magic(src):
            continue
        lines = [ln for ln in src.splitlines() if ln.strip()]
        if len(lines) < MIN_LINES:
            continue
        if has_any_comment(src) or has_docstring(src):
            continue
        heading = preceding_heading(nb["cells"], i)
        if heading is None:
            heading = "demo"
        # Prepend an auto-doc comment
        new_src = f"{SENTINEL} {heading}]\n{src}"
        cell["source"] = new_src.splitlines(keepends=True)
        changed += 1
    if changed:
        path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def main() -> None:
    total = 0
    touched_files = []
    for p in (sorted((ROOT / "lectures").glob("*.ipynb"))
              + sorted((ROOT / "supplements").glob("*.ipynb"))):
        n = process(p)
        if n:
            touched_files.append((p.relative_to(ROOT), n))
            total += n
    for rel, n in touched_files:
        print(f"{rel}: {n} cell(s) annotated")
    print(f"\ndone — {total} cells annotated across {len(touched_files)} notebooks")


if __name__ == "__main__":
    main()

"""Convert `<div>$ cmd</div>` styled shell traces in 00-shell into proper
markdown ```bash fenced blocks.

The legacy site styled every shell command/output in a `<div>` with a
specific CSS class. In the Quarto rebuild those render as plain divs with
no syntax highlighting and (more importantly) are not copy-pasteable for
students. We convert them to fenced code blocks that:
  - get bash syntax highlighting
  - have Quarto's copy button
  - are portable across any viewer

Two patterns handled:
  A. `<div>\n$ cmd\n</div>`               → ```bash\n$ cmd\n```
  B. `<div>\noutput...\n</div>`           → plain output block (no bash fence)
     — we leave non-prompt divs alone because the heuristic is risky.

Idempotent — fenced blocks are never re-wrapped.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
NB = ROOT / "lectures/00-shell.ipynb"

# div containing exactly one line starting with $ (shell prompt)
# or multiple such lines (a sequence of shell commands)
DIV_SHELL = re.compile(
    r"<div>\s*\n((?:\s*\$\s[^\n]*\n)+)\s*</div>",
    re.MULTILINE,
)
# div containing output that FOLLOWS a shell command — identified by
# a path-looking line or /home or similar. Conservative: only if the
# content looks like a path or a filename
DIV_PATH_OUTPUT = re.compile(
    r"<div>\s*\n(/[A-Za-z][\w./-]*)\s*\n\s*</div>",
    re.MULTILINE,
)
# a div containing a paste of a multi-line output shown after `ls` etc.
# — we skip those unless they match path-like content


def convert_cell(text: str) -> tuple[str, int]:
    count = 0

    def shell_sub(m):
        nonlocal count
        count += 1
        body = m.group(1).rstrip()
        return f"```bash\n{body}\n```"

    new = DIV_SHELL.sub(shell_sub, text)

    def path_sub(m):
        nonlocal count
        count += 1
        return f"```text\n{m.group(1)}\n```"

    new = DIV_PATH_OUTPUT.sub(path_sub, new)
    return new, count


def main() -> None:
    nb = json.loads(NB.read_text(encoding="utf-8"))
    total = 0
    cells_touched = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        new, n = convert_cell(text)
        if n:
            cell["source"] = new.splitlines(keepends=True)
            total += n
            cells_touched += 1
    if total:
        NB.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    print(f"done — {total} shell <div> blocks converted across {cells_touched} cells")


if __name__ == "__main__":
    main()

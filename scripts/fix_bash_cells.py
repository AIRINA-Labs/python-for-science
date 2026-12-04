"""Convert Batch-1 'bash' demo code cells to markdown code blocks.

Batch-1 inserted shell-command demos (git branch/remote, WSL install,
PATH / .bashrc) as executable code cells with `!` prefixes. Running
`!git clone https://github.com/user/repo.git` under nbconvert hangs
on a network attempt and hits the per-cell timeout.

These demos are illustrative, not meant to run inside a Python kernel.
Convert each affected code cell to a markdown cell with a ```bash
fenced block carrying the original command text. Leaves Python code
cells alone.

Idempotent via a `batch1-bash:<key>-md-v1` sentinel on the new
markdown cell.
"""
from __future__ import annotations
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Each (notebook, substring-of-first-line) identifies a cell to convert.
# Looking for the batch-1 bash cells only.
TARGETS = {
    "lectures/00-shell.ipynb": [
        "# In an elevated PowerShell",       # WSL install
        "echo $PATH",                        # PATH / env
    ],
    "lectures/04-git.ipynb": [
        "git branch feature/new-solver",     # branches
        "git clone https://github.com/user", # remotes (contains the clone)
    ],
}

SENTINEL = "<!-- batch1-bash-to-md-v1 -->"


def cell_text(cell: dict) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def process(path: pathlib.Path, substrings: list[str]) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = cell_text(cell)
        if SENTINEL in src:
            continue
        if not any(sub in src for sub in substrings):
            continue
        # Strip leading `!` (nbconvert-shell-escape) from each line.
        stripped = []
        for ln in src.splitlines():
            if ln.startswith("!"):
                stripped.append(ln[1:])
            else:
                stripped.append(ln)
        bash_body = "\n".join(stripped).strip()
        md_body = f"{SENTINEL}\n```bash\n{bash_body}\n```\n"
        nb["cells"][i] = {
            "cell_type": "markdown",
            "metadata": {},
            "source": md_body.splitlines(keepends=True),
        }
        changed += 1
    if changed:
        path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return changed


def main() -> None:
    total = 0
    for rel, subs in TARGETS.items():
        n = process(ROOT / rel, subs)
        if n:
            print(f"{rel}: {n} bash cell(s) converted to markdown")
            total += n
    print(f"\ndone — {total} cells converted")


if __name__ == "__main__":
    main()

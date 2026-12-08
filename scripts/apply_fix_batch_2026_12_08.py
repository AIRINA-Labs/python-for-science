"""Fix batch 2026-12-08 — 3 corrections trouvees en inspection visuelle :

1. L04 — ajouter section 'Installation & verification' avant git --help
   (3 cellules, pos 8, avant le ## Git --help heading).

2. challenge-1 + challenge-2 — callout 'Lesson mapping' s'affichait en
   double (une fois comme barre de titre Quarto, une fois comme H2
   dans le body). Fix : passer a `::: {.callout-note title="..."}` et
   retirer le `## Lesson mapping` du body.

3. L17 cell 8 — tableau markdown 'JSON <-> Python type mapping' ecrit
   sur une seule ligne (pipes concatenees), ne rend pas comme table.
   Fix : inserer des newlines entre header, separator, et chaque row.

Idempotent via sentinel `fix-batch-2026-12-08-v1`.
"""
from __future__ import annotations
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell
import sys
import io
import uuid
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "fix-batch-2026-12-08-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def md_cell(source: str):
    c = new_markdown_cell(source=source)
    c["id"] = uuid.uuid4().hex[:12]
    return c


def code_cell(source: str):
    c = new_code_cell(source=source)
    c["id"] = uuid.uuid4().hex[:12]
    return c


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


# ---------------- Fix 1 : L04 installation ---------------- #

L04_INSTALL_CELLS = [
    md_cell(
        '<a id="installation-and-verification"></a>\n\n'
        '## Installation and verification\n\n'
        'Before anything else, check whether Git is already installed. In a terminal :\n\n'
        '```bash\n'
        '$ git --version\n'
        '```\n\n'
        'If this prints something like `git version 2.44.0`, you are ready — skip to the next '
        'section. If instead you get `command not found` (or `\'git\' is not recognized ...` on '
        'Windows), install it per your OS.\n'
    ),
    md_cell(
        '**Windows** — install from `winget` (modern Windows 10/11 default) or the official bundle, '
        'which also gives you **Git Bash**, a Unix-like shell used for the rest of the course :\n\n'
        '```powershell\n'
        'winget install --id Git.Git -e --source winget\n'
        '```\n\n'
        'Or download the installer from <https://git-scm.com/download/win>.\n\n'
        '**macOS** — if you have the Apple command-line tools, Git ships with them. Otherwise '
        '`xcode-select --install` installs them. For a newer version, use Homebrew :\n\n'
        '```bash\n'
        '$ xcode-select --install          # Apple command-line tools (includes git)\n'
        '$ brew install git                # or, via Homebrew (newer version)\n'
        '```\n\n'
        '**Linux (Debian / Ubuntu)** :\n\n'
        '```bash\n'
        '$ sudo apt update && sudo apt install -y git-all\n'
        '```\n\n'
        '**Linux (Fedora / RHEL)** :\n\n'
        '```bash\n'
        '$ sudo dnf install git-all\n'
        '```\n'
    ),
    md_cell(
        'Open a **new** terminal (shell PATH gets refreshed) and verify :\n\n'
        '```bash\n'
        '$ git --version\n'
        'git version 2.44.0\n'
        '```\n\n'
        'One extra reflex worth taking now — set your default branch name to `main` (modern '
        'convention, matches GitHub defaults) so Git stops warning you on each `git init` :\n\n'
        '```bash\n'
        '$ git config --global init.defaultBranch main\n'
        '```\n\n'
        'You are set. The next section covers `git --help`, then `git config`, then your first repo.\n'
    ),
]


def fix_l04_install(nb_path: Path) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return f"{nb_path.name}: unchanged"
    # Find the cell with '## Git --help' heading
    target = -1
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        if 'id="git-help-getting-help"' in s or "## Git --help" in s:
            target = i
            break
    if target < 0:
        return f"{nb_path.name}: anchor not found, SKIPPED"
    for i, nc in enumerate(L04_INSTALL_CELLS):
        nb.cells.insert(target + i, nc)
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return f"{nb_path.name}: inserted {len(L04_INSTALL_CELLS)} install cells at pos {target}"


# ---------------- Fix 2 : challenge-1 + challenge-2 callout title ---------------- #

def fix_challenge_callout(nb_path: Path) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return f"{nb_path.name}: unchanged"
    changed = False
    for c in nb.cells:
        if c["cell_type"] != "markdown":
            continue
        src = cell_src(c)
        if src.startswith("::: {.callout-note}") and "## Lesson mapping" in src:
            new = src.replace(
                "::: {.callout-note}\n## Lesson mapping\n\n",
                '::: {.callout-note title="Lesson mapping"}\n',
            )
            if new != src:
                c["source"] = new
                changed = True
    if changed:
        mark_sentinel(nb)
        nbformat.write(nb, nb_path)
        return f"{nb_path.name}: callout title promoted to attribute (no more duplicate heading)"
    return f"{nb_path.name}: no matching callout found"


# ---------------- Fix 3 : L17 cell 8 JSON table ---------------- #

L17_FIXED_TABLE = """**JSON ↔ Python type mapping:**

| JSON | Python |
|------|--------|
| `{}` object | `dict` |
| `[]` array | `list` |
| `"string"` | `str` |
| `123` / `3.14` | `int` / `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |"""


def fix_l17_json_table(nb_path: Path) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return f"{nb_path.name}: unchanged"
    found = False
    for c in nb.cells:
        if c["cell_type"] != "markdown":
            continue
        src = cell_src(c)
        # Fingerprint : collapsed table with 'JSON ↔ Python type mapping' and no newlines between rows
        if src.startswith("**JSON ↔ Python type mapping:**") and "|------|--------||" in src:
            c["source"] = L17_FIXED_TABLE
            found = True
            break
    if found:
        mark_sentinel(nb)
        nbformat.write(nb, nb_path)
        return f"{nb_path.name}: JSON<->Python type mapping table rewritten with newlines"
    return f"{nb_path.name}: collapsed JSON table not found"


def main() -> int:
    print(fix_l04_install(ROOT / "lectures" / "04-git.ipynb"))
    print(fix_challenge_callout(ROOT / "supplements" / "challenge-1.ipynb"))
    print(fix_challenge_callout(ROOT / "supplements" / "challenge-2.ipynb"))
    print(fix_l17_json_table(ROOT / "lectures" / "17-data-apis.ipynb"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

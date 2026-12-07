"""Passe 3.6 — Forme (HTML lab-0, PEP 8 L07, codecogs removal).

Fixes mecanisables de forme. Idempotent via `passe-3-6-v1` sentinel.

Covers :
- supplements/lab-0.ipynb : <font color=X>Text</span> -> <span style="color:X">Text</span>
  (HTML cassé : ouverture font deprecated + fermeture span incorrecte)
- supplements/lab-0.ipynb : <left> -> <div style="text-align:left"> (HTML2 obsolete)
- supplements/lab-0.ipynb : supprime les cellules codecogs.com (8 cellules
  redondantes avec MathJax natif Quarto)
- lectures/07-functions.ipynb : PEP 8 camelCase -> snake_case pour les 6
  fonctions user-defined (surfaceVolumeSphere -> surface_volume_sphere,
  volumeSphere -> volume_sphere, tableMultiplication -> table_multiplication,
  squareArea -> square_area, myFunction -> my_function, unDict -> un_dict),
  avec mise a jour de tous les appels.
"""
from __future__ import annotations
import nbformat
import re
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-6-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def set_src(cell, new: str) -> None:
    cell["source"] = new


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


# ---------- lab-0 HTML fixes ---------- #

def _fix_font_tag(s: str) -> str:
    """<font color=X>Text</span> or </font> -> <span style="color:X">Text</span>."""
    # Pattern 1 : <font color=X>Text</span> (mismatched closing tag)
    s = re.sub(
        r'<font\s+color=([a-zA-Z#][a-zA-Z0-9#]*)\s*>([^<]*?)</span>',
        r'<span style="color:\1">\2</span>',
        s,
    )
    # Pattern 2 : <font color=X>Text</font>
    s = re.sub(
        r'<font\s+color=([a-zA-Z#][a-zA-Z0-9#]*)\s*>([^<]*?)</font>',
        r'<span style="color:\1">\2</span>',
        s,
    )
    # Pattern 3 : `<font color=X>` as a bare opening tag (example line)
    s = re.sub(
        r'<font\s+color=([a-zA-Z|]+)\s*>',
        r'<span style="color:X">',
        s,
    )
    return s


def _fix_left_tag(s: str) -> str:
    """<left> -> <div style="text-align:left">, </left> -> </div>."""
    s = s.replace("<left>", '<div style="text-align:left">')
    s = s.replace("</left>", "</div>")
    return s


def fix_lab_0_html(nb_path: Path) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    # 1. Fix HTML tags in all cells
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        new = s
        if "<font" in new or "</font>" in new:
            new = _fix_font_tag(new)
        if "<left>" in new or "</left>" in new:
            new = _fix_left_tag(new)
        if new != s:
            set_src(c, new)
            changes.append(f"lab-0 cell {i}: HTML tags fixed")

    # 2. Remove codecogs.com cells (8 redondant with MathJax)
    cells_to_remove = []
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        if "latex.codecogs.com" in s:
            cells_to_remove.append(i)

    # Remove from the end to preserve indices
    for i in reversed(cells_to_remove):
        del nb.cells[i]
        changes.append(f"lab-0 cell {i}: codecogs removed")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


# ---------- L07 PEP 8 snake_case ---------- #

L07_CAMEL_TO_SNAKE = {
    "surfaceVolumeSphere": "surface_volume_sphere",
    "volumeSphere":        "volume_sphere",
    "tableMultiplication": "multiplication_table",  # idiome Python plus naturel
    "squareArea":          "square_area",
    "myFunction":          "my_function",
    "unDict":              "un_dict",
}


def fix_l07_pep8(nb_path: Path) -> list[str]:
    """Rename camelCase -> snake_case and update all call sites."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        new = s
        for camel, snake in L07_CAMEL_TO_SNAKE.items():
            # Word-boundary replacement (catches both definitions and call sites)
            new = re.sub(rf"\b{re.escape(camel)}\b", snake, new)
        if new != s:
            set_src(c, new)
            changes.append(f"L07 cell {i}: camelCase -> snake_case")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def main() -> int:
    report = {}
    report["lab-0 HTML + codecogs"] = fix_lab_0_html(
        ROOT / "supplements" / "lab-0.ipynb"
    )
    report["07-functions PEP 8"] = fix_l07_pep8(
        ROOT / "lectures" / "07-functions.ipynb"
    )

    print("Passe 3.6 — Forme report")
    print("=" * 60)
    total = 0
    for nb, changes in report.items():
        if changes and changes != ["unchanged"]:
            print(f"\n{nb}:")
            for c in changes:
                print(f"  {c}")
                total += 1
        else:
            print(f"\n{nb}: {changes[0] if changes else 'no changes'}")
    print(f"\n{'=' * 60}\nTotal changes: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

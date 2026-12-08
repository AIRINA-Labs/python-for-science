"""Fix YAML escape error in L12 fig-cap directives.

Quarto publish build was failing on L12 because YAML double-quoted
strings interpret \\s and \\p as unknown escape sequences. Cells 52
and 71 had \\sin, \\sqrt, \\pi in fig-cap values. Fix : double every
backslash in fig-cap strings so YAML parses \\\\ -> \\ and MathJax
receives \\sin / \\sqrt / \\pi as expected.

Idempotent via sentinel `fix-l12-yaml-backslash-v1`.
"""
from __future__ import annotations
import nbformat
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "fix-l12-yaml-backslash-v1"
ROOT = Path(__file__).resolve().parent.parent

REPLACEMENTS = [
    # (unescaped, double-escaped)
    (r'\sin', r'\\sin'),
    (r'\cos', r'\\cos'),
    (r'\tan', r'\\tan'),
    (r'\sqrt', r'\\sqrt'),
    (r'\pi', r'\\pi'),
    (r'\log', r'\\log'),
    (r'\exp', r'\\exp'),
    (r'\frac', r'\\frac'),
    (r'\int', r'\\int'),
    (r'\sum', r'\\sum'),
    (r'\theta', r'\\theta'),
    (r'\sigma', r'\\sigma'),
    (r'\alpha', r'\\alpha'),
    (r'\beta', r'\\beta'),
    (r'\gamma', r'\\gamma'),
    (r'\delta', r'\\delta'),
    (r'\omega', r'\\omega'),
    (r'\mu', r'\\mu'),
    (r'\nabla', r'\\nabla'),
]


def main() -> int:
    nb_path = ROOT / "lectures" / "12-matplotlib.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if SENTINEL in nb.metadata.get("pypro_passes", []):
        print("L12 yaml backslash: unchanged")
        return 0
    patched = 0
    for i, c in enumerate(nb.cells):
        if c["cell_type"] != "code":
            continue
        src = c.get("source", "")
        if isinstance(src, list):
            src = "".join(src)
        new_lines = []
        changed = False
        for ln in src.split("\n"):
            if ln.lstrip().startswith("#|") and ("fig-cap:" in ln or "fig-alt:" in ln):
                for raw, esc in REPLACEMENTS:
                    # Only replace if not already doubled
                    if raw in ln and esc not in ln:
                        ln = ln.replace(raw, esc)
                        changed = True
            new_lines.append(ln)
        if changed:
            c["source"] = "\n".join(new_lines)
            patched += 1
            print(f"  patched cell {i}")
    if patched:
        passes = list(nb.metadata.get("pypro_passes", []))
        passes.append(SENTINEL)
        nb.metadata["pypro_passes"] = passes
        nbformat.write(nb, nb_path)
    print(f"L12: {patched} cell(s) with fig-cap backslashes doubled")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

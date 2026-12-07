"""Passe 3.1 — Correctness fixes before re-execution.

Applies the fixes that don't require manual kernel work, in a single
script. Idempotent via `passe-3-1-v1` sentinel in notebook metadata.

Covers:
- L07: PI → pi in surfaceVolumeSphere + volumeSphere
- L09: un-comment else/finally blocks that were producing stale outputs
- L09: complete the truncated "You can't ....." message
- L10: np.random.seed + np.random.randint → np.random.default_rng + rng.integers
- L10: mask with `*` → `&` + parentheses
- L11: legacy RNG → default_rng
- L12: legacy RNG → default_rng

After this script runs, trigger .github/workflows/execute-notebooks.yml
to validate the corrected cells still execute. Outputs in the .ipynb
files are left as-is where they were correct, and are corrected manually
where the code changed (e.g. RNG produces different numbers).
"""
from __future__ import annotations
import nbformat
import re
import sys
import io
from pathlib import Path

# Force UTF-8 stdout for Windows default cp1252 terminals.
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-1-v2"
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


def fix_l07(nb_path: Path) -> list[str]:
    """L07: PI → pi in surfaceVolumeSphere + volumeSphere."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        s = cell_src(c)
        if "PI" in s and ("surfaceVolumeSphere" in s or "volumeSphere" in s):
            new = re.sub(r"\bPI\b", "pi", s)
            if new != s:
                set_src(c, new)
                changes.append(f"L07 cell {i}: PI → pi")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_l09(nb_path: Path) -> list[str]:
    """L09: un-comment else/finally blocks + complete truncated message."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        s = cell_src(c)
        new = s
        # Un-comment else/finally that were previously `#else:` / `#finally:`
        # to make outputs match what's printed.
        new = re.sub(
            r"^(\s*)#\s*(else:\s*)$",
            r"\1\2",
            new,
            flags=re.MULTILINE,
        )
        new = re.sub(
            r"^(\s*)#\s*(finally:\s*)$",
            r"\1\2",
            new,
            flags=re.MULTILINE,
        )
        # Un-comment `# print(...)` lines that are inside an else/finally
        # we just un-commented (heuristic: an indented `# print(`).
        new = re.sub(
            r"^(\s{4,})#\s*(print\()",
            r"\1\2",
            new,
            flags=re.MULTILINE,
        )
        # Complete truncated "You can't ....." message
        new = new.replace(
            '"You can\'t ....."',
            '"You can\'t divide by zero or use incompatible types!"',
        )
        new = new.replace(
            "'You can\\'t .....'",
            "'You can\\'t divide by zero or use incompatible types!'",
        )
        if new != s:
            set_src(c, new)
            changes.append(f"L09 cell {i}: un-commented else/finally + msg")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def modernize_rng(nb_path: Path, lecture_tag: str) -> list[str]:
    """L10/L11/L12: legacy RNG → default_rng.

    Rewrites:
      np.random.seed(N)        → rng = np.random.default_rng(N)
      np.random.randint(...)   → rng.integers(...)
      np.random.randn(...)     → rng.standard_normal(...)
      np.random.normal(...)    → rng.normal(...)
      np.random.random(...)    → rng.random(...)

    L10 cell 54 fix: mask with `*` → `&` + parentheses.
    """
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]

    # Ensure a global rng variable exists in the first code cell that imports numpy
    # OR insert it in the first code cell with np.random.* usage.
    rng_defined = False

    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        s = cell_src(c)
        orig = s

        # 1. Replace np.random.seed(N) with a default_rng(N) assignment.
        def seed_sub(m):
            nonlocal rng_defined
            seed = m.group(1)
            rng_defined = True
            return f"rng = np.random.default_rng({seed})"

        s = re.sub(r"np\.random\.seed\(([^)]+)\)", seed_sub, s)

        # 2. If this cell uses np.random.X but no rng defined yet,
        #    inject rng = default_rng(0) at the top.
        uses_legacy_random = re.search(
            r"np\.random\.(randint|randn|normal|random)\b", s
        )
        if uses_legacy_random and not rng_defined:
            # Only inject once per notebook — use the first such cell
            if "import numpy" in s or "from numpy" in s:
                # Insert after the import line
                s = re.sub(
                    r"(import numpy as np\n|from numpy[^\n]+\n)",
                    r"\1rng = np.random.default_rng(0)\n",
                    s,
                    count=1,
                )
            else:
                # Just prepend
                s = "rng = np.random.default_rng(0)\n" + s
            rng_defined = True

        # 3. Replace legacy calls.
        s = re.sub(r"np\.random\.randint\(", "rng.integers(", s)
        s = re.sub(r"np\.random\.randn\(", "rng.standard_normal(", s)
        s = re.sub(r"np\.random\.normal\(", "rng.normal(", s)
        s = re.sub(r"np\.random\.random\(", "rng.random(", s)

        # 4. L10 cell 54 boolean mask bug: (a > X) * (a < Y) → (a > X) & (a < Y)
        #    Heuristic: parenthesized comparisons separated by `*`
        if lecture_tag == "L10":
            s = re.sub(
                r"(\([^()]*[<>=!][^()]*\))\s*\*\s*(\([^()]*[<>=!][^()]*\))",
                r"\1 & \2",
                s,
            )

        if s != orig:
            set_src(c, s)
            changes.append(f"{lecture_tag} cell {i}: RNG/mask modernized")

    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def main() -> int:
    report = {}

    report["07-functions"] = fix_l07(ROOT / "lectures" / "07-functions.ipynb")
    report["09-errors-debugging"] = fix_l09(
        ROOT / "lectures" / "09-errors-debugging.ipynb"
    )
    report["10-numpy-1"] = modernize_rng(
        ROOT / "lectures" / "10-numpy-1.ipynb", "L10"
    )
    report["11-numpy-2"] = modernize_rng(
        ROOT / "lectures" / "11-numpy-2.ipynb", "L11"
    )
    report["12-matplotlib"] = modernize_rng(
        ROOT / "lectures" / "12-matplotlib.ipynb", "L12"
    )

    print("Passe 3.1 — Correctness report")
    print("=" * 60)
    for nb, changes in report.items():
        print(f"\n{nb}:")
        for c in changes:
            print(f"  {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

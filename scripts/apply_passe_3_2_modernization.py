"""Passe 3.2 — API modernization.

Applies conservative text-based fixes for API deprecations and outdated
references. Idempotent via `passe-3-2-v1` sentinel in notebook metadata.

Covers (safe text replacements only — f-strings and pathlib refactors
are deferred to a targeted editorial pass):
- URLs numpy : docs.scipy.org → numpy.org/doc/stable
- L04: `master` → `main` in narration (where unambiguous)
- L10/L11: `np.dot(x, y)` → `x @ y`, `x.dot(y)` → `x @ y`
- L11: `eig(A)` → `eigh(A)` in appendix linalg section
- L12: `plt.cm.hot` → `plt.cm.viridis`
- L08 / L16: `@lru_cache(None)` / `@lru_cache(maxsize=None)` → `@cache`
            + add `from functools import cache` if missing
- L01: references to Python 2.7 as an active alternative → simplified
- L01: remove mentions of deprecated nbextensions
- lab-prerequisites: Python 3.13 → 3.15 where it designates the target
"""
from __future__ import annotations
import nbformat
import re
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-2-v2"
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


# ---------- Reusable text transforms ---------- #

def url_numpy_fix(s: str) -> str:
    """docs.scipy.org/doc/numpy/ → numpy.org/doc/stable/."""
    s = s.replace("docs.scipy.org/doc/numpy/reference/",
                  "numpy.org/doc/stable/reference/")
    s = s.replace("docs.scipy.org/doc/numpy-dev/reference/",
                  "numpy.org/doc/stable/reference/")
    s = s.replace("docs.scipy.org/doc/numpy/", "numpy.org/doc/stable/")
    return s


def dot_to_matmul(s: str) -> str:
    """Replace np.dot(x, y) and x.dot(y) with x @ y.
    Conservative: only when the operands look simple (no commas inside).
    """
    # np.dot(a, b) when a and b are simple identifiers or array literals
    s = re.sub(
        r"np\.dot\(\s*([A-Za-z_][\w\.]*)\s*,\s*([A-Za-z_][\w\.]*)\s*\)",
        r"\1 @ \2",
        s,
    )
    # x.dot(y) where y is a simple identifier
    s = re.sub(
        r"([A-Za-z_][\w]*)\.dot\(\s*([A-Za-z_][\w\.]*)\s*\)",
        r"\1 @ \2",
        s,
    )
    return s


def lru_cache_to_cache(s: str) -> tuple[str, bool]:
    """@lru_cache(None) or @lru_cache(maxsize=None) → @cache.
    Returns (new_source, needs_cache_import).
    """
    needs_import = False
    def sub(m):
        nonlocal needs_import
        needs_import = True
        return "@cache"
    s2 = re.sub(r"@lru_cache\(\s*(None|maxsize\s*=\s*None)\s*\)", sub, s)
    if needs_import and "cache" not in s2.split("\n")[0:5]:
        # Add from functools import cache if not already there
        if "from functools import" in s2 and "cache" not in s2.split("from functools import")[1].split("\n")[0]:
            s2 = re.sub(
                r"from functools import ([^\n]+)",
                lambda m: f"from functools import {m.group(1).strip()}, cache" if "cache" not in m.group(1) else m.group(0),
                s2,
                count=1,
            )
        elif "import functools" in s2:
            # Already has functools, no need to add
            pass
        else:
            # Prepend import
            s2 = "from functools import cache\n" + s2
    return s2, needs_import


# ---------- Per-notebook fixes ---------- #

def fix_numpy_urls(nb_path: Path) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        new = url_numpy_fix(s)
        if new != s:
            set_src(c, new)
            changes.append(f"cell {i}: numpy URL updated")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_l04_master_to_main(nb_path: Path) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        if c.cell_type != "markdown":
            continue
        s = cell_src(c)
        new = s
        # Narrative: "master or trunk" → "main (historically master)"
        new = new.replace(
            "usually called `master` or `trunk`",
            "usually called `main` (historically `master`)",
        )
        new = new.replace(
            "usually called *master* or *trunk*",
            "usually called *main* (historically *master*)",
        )
        # Simulated git output: [master (root-commit) ...] → [main (root-commit) ...]
        new = re.sub(
            r"\[master \(root-commit\)",
            "[main (root-commit)",
            new,
        )
        if new != s:
            set_src(c, new)
            changes.append(f"L04 cell {i}: master → main")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_dot_in_numpy(nb_path: Path, tag: str) -> list[str]:
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        s = cell_src(c)
        new = dot_to_matmul(s)
        if new != s:
            set_src(c, new)
            changes.append(f"{tag} cell {i}: np.dot / .dot → @")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_l11_eigh(nb_path: Path) -> list[str]:
    """L11 appendix linalg: on symmetric/Hermitian matrix prefer eigh over eig."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        s = cell_src(c)
        new = s
        # Conservative: swap np.linalg.eig(A) → np.linalg.eigh(A) only in cells that
        # contain a symmetric matrix construction hint (A = A.T, or a definition
        # like np.array([[1,2,3],[2,4,5],[3,5,6]]) which is likely symmetric)
        if "np.linalg.eig(" in s and ("symmetric" in s.lower() or "hermitian" in s.lower() or "A.T" in s):
            new = new.replace("np.linalg.eig(", "np.linalg.eigh(")
        if new != s:
            set_src(c, new)
            changes.append(f"L11 cell {i}: eig → eigh on symmetric matrix")
    # Also check markdown cells that describe eig/eigh for future-proofing (no change needed now)
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_l12_colormap(nb_path: Path) -> list[str]:
    """plt.cm.hot → plt.cm.viridis (perceptually uniform, colorblind-friendly)."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        s = cell_src(c)
        new = s.replace("plt.cm.hot", "plt.cm.viridis")
        new = new.replace("cmap='hot'", "cmap='viridis'")
        new = new.replace('cmap="hot"', 'cmap="viridis"')
        if new != s:
            set_src(c, new)
            changes.append(f"L12 cell {i}: plt.cm.hot → plt.cm.viridis")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_lru_cache(nb_path: Path, tag: str) -> list[str]:
    """@lru_cache(None) / @lru_cache(maxsize=None) → @cache (Python 3.9+)."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        s = cell_src(c)
        new, replaced = lru_cache_to_cache(s)
        if replaced:
            set_src(c, new)
            changes.append(f"{tag} cell {i}: @lru_cache(None) → @cache")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_l01_obsolete(nb_path: Path) -> list[str]:
    """L01: Python 2.7 reference simplified, nbextensions mention removed."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        new = s
        # Simplify the Python 2.7 vs 3.4 comparison (both outdated in 2026)
        new = new.replace(
            "# the result is 1.5 in Python 3.4 // but 1 in 2.7",
            "# `/` is true division (returns float); `//` is floor division (returns int)",
        )
        new = new.replace(
            "# the result is 1.5 in Python 3.4 // but 1 in 2.7 ",
            "# `/` is true division (returns float); `//` is floor division (returns int) ",
        )
        # Remove jupyter_contrib_nbextensions mentions
        new = re.sub(
            r"jupyter[\-_]contrib[\-_]nbextensions",
            "(deprecated — see Jupyter Lab extensions instead)",
            new,
        )
        if new != s:
            set_src(c, new)
            changes.append(f"L01 cell {i}: Py 2.7 comment + nbext fixed")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def fix_lab_prerequisites(nb_path: Path) -> list[str]:
    """lab-prerequisites: Python 3.13 → 3.15 (course target)."""
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        new = s
        # Target version alignment
        new = new.replace("Python 3.13", "Python 3.15")
        new = new.replace("python=3.13", "python=3.15")
        # Remove orphan HTML comment line if still present
        new = re.sub(
            r'pip install "<!-- removed[^"]*"\s*\n',
            "",
            new,
        )
        if new != s:
            set_src(c, new)
            changes.append(f"lab-prereq cell {i}: Py 3.13 → 3.15 + cleanup")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


def apply_all_to_nb(nb_path: Path, tag: str, transforms: list) -> list[str]:
    """Apply a list of per-cell transforms, write once, mark sentinel.

    `transforms` is a list of callables (src, cell_type) → (new_src, changed, label).
    Each transform decides whether it applies per-cell.
    """
    changes = []
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return ["unchanged"]
    for i, c in enumerate(nb.cells):
        s = cell_src(c)
        new = s
        applied_labels = []
        for tr in transforms:
            new2, label = tr(new, c.cell_type)
            if new2 != new:
                applied_labels.append(label)
                new = new2
        if new != s:
            set_src(c, new)
            changes.append(f"{tag} cell {i}: {', '.join(applied_labels)}")
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return changes


# Per-cell transforms (operate on a single cell's source; return (new, label))
def _t_numpy_url(s, ct):
    new = url_numpy_fix(s)
    return new, ("numpy URL" if new != s else "")

def _t_master_main(s, ct):
    if ct != "markdown":
        return s, ""
    new = s.replace(
        "usually called `master` or `trunk`",
        "usually called `main` (historically `master`)",
    ).replace(
        "usually called *master* or *trunk*",
        "usually called *main* (historically *master*)",
    )
    new = re.sub(r"\[master \(root-commit\)", "[main (root-commit)", new)
    return new, ("master → main" if new != s else "")

def _t_dot_matmul(s, ct):
    if ct != "code":
        return s, ""
    new = dot_to_matmul(s)
    return new, (".dot → @" if new != s else "")

def _t_eigh(s, ct):
    if ct != "code":
        return s, ""
    if "np.linalg.eig(" in s and ("symmetric" in s.lower() or "hermitian" in s.lower() or "A.T" in s):
        new = s.replace("np.linalg.eig(", "np.linalg.eigh(")
        return new, ("eig → eigh" if new != s else "")
    return s, ""

def _t_colormap(s, ct):
    if ct != "code":
        return s, ""
    new = s.replace("plt.cm.hot", "plt.cm.viridis")
    new = new.replace("cmap='hot'", "cmap='viridis'")
    new = new.replace('cmap="hot"', 'cmap="viridis"')
    return new, ("plt.cm.hot → viridis" if new != s else "")

def _t_lru_cache(s, ct):
    if ct != "code":
        return s, ""
    new, replaced = lru_cache_to_cache(s)
    return new, ("@lru_cache → @cache" if replaced else "")

def _t_py27_nbext(s, ct):
    new = s.replace(
        "# the result is 1.5 in Python 3.4 // but 1 in 2.7",
        "# `/` is true division (returns float); `//` is floor division (returns int)",
    )
    new = re.sub(
        r"jupyter[\-_]contrib[\-_]nbextensions",
        "(deprecated — see Jupyter Lab extensions instead)",
        new,
    )
    return new, ("Py2.7/nbext" if new != s else "")

def _t_lab_prereq_version(s, ct):
    new = s.replace("Python 3.13", "Python 3.15")
    new = new.replace("python=3.13", "python=3.15")
    new = re.sub(r'pip install "<!-- removed[^"]*"\s*\n', "", new)
    return new, ("Py3.13→3.15" if new != s else "")


def main() -> int:
    report = {}

    report["01-intro-python"] = apply_all_to_nb(
        ROOT / "lectures" / "01-intro-python.ipynb", "L01",
        [_t_py27_nbext],
    )
    report["04-git"] = apply_all_to_nb(
        ROOT / "lectures" / "04-git.ipynb", "L04",
        [_t_master_main],
    )
    report["08-recursion-lambda"] = apply_all_to_nb(
        ROOT / "lectures" / "08-recursion-lambda.ipynb", "L08",
        [_t_lru_cache],
    )
    report["10-numpy-1"] = apply_all_to_nb(
        ROOT / "lectures" / "10-numpy-1.ipynb", "L10",
        [_t_numpy_url, _t_dot_matmul],
    )
    report["11-numpy-2"] = apply_all_to_nb(
        ROOT / "lectures" / "11-numpy-2.ipynb", "L11",
        [_t_numpy_url, _t_dot_matmul, _t_eigh],
    )
    report["12-matplotlib"] = apply_all_to_nb(
        ROOT / "lectures" / "12-matplotlib.ipynb", "L12",
        [_t_colormap],
    )
    report["16-decorators"] = apply_all_to_nb(
        ROOT / "lectures" / "16-decorators.ipynb", "L16",
        [_t_lru_cache],
    )
    report["lab-prerequisites"] = apply_all_to_nb(
        ROOT / "supplements" / "lab-prerequisites.ipynb", "lab-prereq",
        [_t_lab_prereq_version],
    )

    print("Passe 3.2 — API modernization report")
    print("=" * 60)
    total_changes = 0
    for nb, changes in report.items():
        if changes and changes != ["unchanged"]:
            print(f"\n{nb}:")
            for c in changes:
                print(f"  {c}")
                total_changes += 1
        else:
            print(f"\n{nb}: {changes[0] if changes else 'no changes'}")
    print(f"\n{'='*60}\nTotal changes applied: {total_changes}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

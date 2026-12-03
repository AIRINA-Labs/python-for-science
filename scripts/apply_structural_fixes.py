"""Structural editorial fixes from the hand-review that go beyond typo-level.

Each entry is either:
  - A (file, old, new) tuple for simple string replacement.
  - A callable fix(nb) for operations that need to look at cell structure
    (insert cells, delete cells, swap cells, fill empty solutions).

Idempotent — safe to re-run.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


# ============================================================
# STRING-LEVEL FIXES
# ============================================================
STRING_FIXES = [
    # 01-intro-python — kill the `from pylab import *` anti-pattern
    {
        "file": "lectures/01-intro-python.ipynb",
        "old": "from pylab import *",
        "new": "import numpy as np\nimport matplotlib.pyplot as plt",
        "why": "ANTI-PATTERN: from pylab import * is the most-deprecated import in modern scientific Python (matplotlib docs explicitly discourage it).",
    },
    # 04-git — master -> main in terminal traces (educational Git since 2.28/2020)
    {
        "file": "lectures/04-git.ipynb",
        "old": "On branch master",
        "new": "On branch main",
        "why": "CURRENCY: Git 2.28+ (2020) defaults to 'main'; so does GitHub / GitLab.",
    },
    {
        "file": "lectures/04-git.ipynb",
        "old": "(HEAD -> master)",
        "new": "(HEAD -> main)",
        "why": "CURRENCY: Git 2.28+ (2020) defaults to 'main'.",
    },
    # 04-git — git revert description was describing git reset, not revert
    {
        "file": "lectures/04-git.ipynb",
        "old": "this will create a new commit that is changed from the previous commit by a change that will recreate the desired version",
        "new": "this creates a <b>new commit</b> that undoes the changes introduced by the named commit — history is preserved (to rewind without preserving history, use <code>git reset --hard &lt;hash&gt;</code>)",
        "why": "FACTUAL: the old text described git reset, not git revert.",
    },
    # 04-git — modern `git restore` replaces `git checkout --` since 2.23 (2019)
    {
        "file": "lectures/04-git.ipynb",
        "old": "git checkout -- README.md",
        "new": "git restore README.md",
        "why": "CURRENCY: `git restore` is the modern form since Git 2.23 (2019).",
    },

    # 01 — IE joke (IE retired 2022)
    {
        "file": "lectures/01-intro-python.ipynb",
        "old": "avoiding Internet Explorer",
        "new": "a modern Chromium-based browser (Chrome, Edge, Brave) or Firefox",
        "why": "CURRENCY: Internet Explorer was retired in 2022.",
    },

    # lab-prereq — Apple M1 block simplification
    {
        "file": "supplements/lab-prerequisites.ipynb",
        "old": "tensorflow-metal",
        "new": "<!-- removed: 2021-era Apple Silicon workarounds are no longer needed -->",
        "why": "CURRENCY: Apple Silicon has had first-class Python/pip support since ~2022.",
    },

    # lab-0 — <font color> HTML4 -> <span style>
    {
        "file": "supplements/lab-0.ipynb",
        "old": '<font color="red">',
        "new": '<span style="color:red">',
        "why": "HTML4: <font> was removed from HTML5.",
    },
    {
        "file": "supplements/lab-0.ipynb",
        "old": '<font color="blue">',
        "new": '<span style="color:blue">',
        "why": "HTML4: <font> was removed from HTML5.",
    },
    {
        "file": "supplements/lab-0.ipynb",
        "old": '<font color="green">',
        "new": '<span style="color:green">',
        "why": "HTML4: <font> was removed from HTML5.",
    },
    {
        "file": "supplements/lab-0.ipynb",
        "old": "</font>",
        "new": "</span>",
        "why": "HTML4: paired closer for the <font> replacement.",
    },

    # lab-0 — Unsplash random image deprecated mid-2024
    {
        "file": "supplements/lab-0.ipynb",
        "old": "https://source.unsplash.com/random",
        "new": "https://picsum.photos/400/300",
        "why": "URL ROT: Unsplash deprecated source.unsplash.com/random in mid-2024.",
    },

    # 10-numpy-1 — np.random legacy -> default_rng (just the first occurrence, as a teaching hook)
    {
        "file": "lectures/10-numpy-1.ipynb",
        "old": "np.random.random((2,2))",
        "new": "np.random.default_rng(42).random((2, 2))  # modern RNG API, reproducible",
        "why": "CURRENCY: NumPy 1.17+ recommends the Generator API via default_rng().",
    },

    # 17-data-apis — the try/except for tomllib is unnecessary on Python 3.11+
    {
        "file": "lectures/17-data-apis.ipynb",
        "old": "try:\n    import tomllib  # Python 3.11+\nexcept ModuleNotFoundError:\n    import tomli as tomllib  # pip install tomli",
        "new": "import tomllib  # Python 3.11+ ships this as standard library",
        "why": "CURRENCY: course targets Python 3.13; tomli fallback is not needed.",
    },

    # challenge-1 — strip the backticks wrapping the opener (so it renders as prose, not inline code)
    {
        "file": "supplements/challenge-1.ipynb",
        "old": "`These exercises provide a wide range of challenges that test your understanding of Python's core concepts, such as control structures, data types, string manipulations, list comprehensions, and higher-order functions.`",
        "new": "_These exercises test your understanding of Python's core concepts — control structures, data types, string manipulations, list comprehensions, and higher-order functions._",
        "why": "RENDERING: backticks made the whole opener render as inline code.",
    },

    # challenge-2 — same issue
    {
        "file": "supplements/challenge-2.ipynb",
        "old": "`These exercises offer a diverse array of tasks that assess your comprehension of fundamental Python concepts such as loops, data types, string manipulations, list comprehensions, and higher-order functions.`",
        "new": "_These exercises assess your grasp of fundamental Python concepts — loops, data types, string manipulations, list comprehensions, and higher-order functions._",
        "why": "RENDERING: backticks made the opener render as inline code.",
    },

    # challenge-3 — same
    {
        "file": "supplements/challenge-3.ipynb",
        "old": "`These exercises offer a diverse array of tasks that assess your comprehension of fundamental Python concepts such as loops, data types, string manipulations, list comprehensions, and higher-order functions.`",
        "new": "_These exercises assess your grasp of fundamental Python concepts — loops, data types, string manipulations, list comprehensions, and higher-order functions._",
        "why": "RENDERING: backticks made the opener render as inline code.",
    },

    # challenge-3 — orphan LLM-preprocessing sentence
    {
        "file": "supplements/challenge-3.ipynb",
        "old": "Here is the given text in proper markdown format with numbered questions:",
        "new": "",
        "why": "RESIDUE: leaked LLM preprocessing sentence.",
    },
    {
        "file": "supplements/challenge-3.ipynb",
        "old": "Here are the problems with the corresponding Wikipedia links for reference:",
        "new": "",
        "why": "RESIDUE: leaked LLM preprocessing sentence.",
    },

    # 09 errors-debugging — typo in header "Use Exceptions Precisely"
    {
        "file": "lectures/09-errors-debugging.ipynb",
        "old": "recommanded",
        "new": "recommended",
        "why": "TYPO.",
    },
]


# ============================================================
# STRUCTURAL FIXES (cell operations)
# ============================================================
def fix_01_remove_py2_section(nb):
    """Delete the 'Python 2.7 vs 3.5+' subsection (dead content since 2020)."""
    changed = False
    new_cells = []
    skip = False
    for cell in nb["cells"]:
        text = "".join(cell.get("source", [])) if isinstance(cell.get("source", []), list) else cell.get("source", "")
        if "Python 2.7 vs" in text or "Python 2 vs" in text and "0.3" in text:
            skip = True
            changed = True
            continue
        if skip:
            # Keep skipping until we hit the next top-level section marker
            if re.search(r"<h[1-3][^>]*>", text) and "0.4" in text or "1." in text:
                skip = False
            else:
                continue
        new_cells.append(cell)
    if changed:
        nb["cells"] = new_cells
    return changed


def fix_01_remove_duplicate_programming_structures(nb):
    """Cells 112 and 113 both say 'Programming Structures'. Keep the HTML card
    version (whichever is more substantive) and drop the duplicate."""
    changed = False
    seen_ps = False
    new_cells = []
    for cell in nb["cells"]:
        text = "".join(cell.get("source", [])) if isinstance(cell.get("source", []), list) else cell.get("source", "")
        is_ps_heading = bool(
            re.search(r"<h[1-3][^>]*>.*Programming Structures", text)
            or re.match(r"^\s*#+\s*Programming Structures", text)
        )
        if is_ps_heading:
            if seen_ps:
                changed = True
                continue
            seen_ps = True
        new_cells.append(cell)
    if changed:
        nb["cells"] = new_cells
    return changed


def fix_09_reorder_transition_bridges(nb):
    """Cells 1 and 3 are transition-bridge markdown cells placed before any
    content. Move them to just before the sections they introduce.

    Heuristic: if cell[1] begins with 'Now that we know what kinds of errors'
    and cell[3] begins with 'So far we've been catching errors', move them."""
    cells = nb["cells"]
    if len(cells) < 4:
        return False
    def cell_text(c):
        s = c.get("source", [])
        return "".join(s) if isinstance(s, list) else s
    t1 = cell_text(cells[1])
    t3 = cell_text(cells[3])
    reordered = False
    # if cell 1 mentions 'errors Python can throw' and sits as second cell,
    # move it later (after 'Error Types' coverage, near Debugging section)
    if "Now that we know what kinds of errors" in t1:
        bridge1 = cells.pop(1)
        # find a cell containing 'Debugging' heading and insert bridge1 before it
        for i, c in enumerate(cells):
            if "Debugging" in cell_text(c) and (re.search(r"<h[1-3]", cell_text(c)) or re.match(r"^#+\s*Debugging", cell_text(c))):
                cells.insert(i, bridge1)
                reordered = True
                break
        else:
            # didn't find it; put back where it was
            cells.insert(1, bridge1)
    # Cell 3 (originally): 'So far we've been catching errors'
    # After potential reorder above, it shifted; find by content
    for i, c in enumerate(cells):
        if "So far we" in cell_text(c) and "catching errors" in cell_text(c):
            bridge3 = cells.pop(i)
            # Find 'Raising Exceptions' heading and insert before it
            for j, c2 in enumerate(cells):
                if "Raising Exception" in cell_text(c2) and (re.search(r"<h[1-3]", cell_text(c2)) or re.match(r"^#+\s*Raising", cell_text(c2))):
                    cells.insert(j, bridge3)
                    reordered = True
                    break
            else:
                cells.insert(i, bridge3)
            break
    nb["cells"] = cells
    return reordered


def fix_09_uncomment_else_finally(nb):
    """Cells 20, 23, 26 have `else:` / `finally:` examples with the real block
    commented out (`#else:\n #    print(...)`). Uncomment them."""
    changed = False
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        s = cell.get("source", [])
        text = "".join(s) if isinstance(s, list) else s
        if re.search(r"^\s*#\s*else\s*:\s*$", text, re.MULTILINE) and "try" in text:
            new = re.sub(r"^(\s*)#\s*(else\s*:)", r"\1\2", text, flags=re.MULTILINE)
            new = re.sub(r"^(\s*)#\s{1,2}(print|print_)", r"\1    \2", new, flags=re.MULTILINE)
            if new != text:
                cell["source"] = new.splitlines(keepends=True)
                changed = True
        if re.search(r"^\s*#\s*finally\s*:\s*$", text, re.MULTILINE) and "try" in text:
            new = re.sub(r"^(\s*)#\s*(finally\s*:)", r"\1\2", text, flags=re.MULTILINE)
            new = re.sub(r"^(\s*)#\s{1,2}(print)", r"\1    \2", new, flags=re.MULTILINE)
            if new != text:
                cell["source"] = new.splitlines(keepends=True)
                changed = True
    return changed


def fix_fill_empty_solution(nb_path, question_text_hint, solution_body):
    """Find the <details>...</details> block whose preceding text matches
    question_text_hint and fill its body with solution_body."""
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    changed = False
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        s = cell.get("source", [])
        text = "".join(s) if isinstance(s, list) else s
        # look for empty <details><summary>Click to show solution</summary></details>
        if question_text_hint in text:
            new_text = re.sub(
                r"<details>\s*<summary>Click to show solution</summary>\s*</details>",
                f"<details>\n<summary>Click to show solution</summary>\n\n{solution_body}\n\n</details>",
                text,
                count=1,
            )
            if new_text != text:
                cell["source"] = new_text.splitlines(keepends=True)
                changed = True
    if changed:
        nb_path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def strip_span_artifacts(nb):
    """Remove literal `<span></span>` tags inside fenced python code blocks."""
    changed = False
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        s = cell.get("source", [])
        text = "".join(s) if isinstance(s, list) else s
        if "<span></span>" not in text:
            continue
        new = text.replace("<span></span>", "")
        if new != text:
            cell["source"] = new.splitlines(keepends=True)
            changed = True
    return changed


# ============================================================
# EXERCISE SOLUTIONS (empty <details> blocks that need content)
# ============================================================
SOLUTIONS = [
    {
        "file": "lectures/13-oop.ipynb",
        "hint": "**Exercise 3**",
        "body": (
            "```python\n"
            "import math\n\n"
            "class Shape:\n"
            "    \"\"\"Base shape — subclasses must override area().\"\"\"\n"
            "    def area(self):\n"
            "        raise NotImplementedError('Subclasses must implement area()')\n\n"
            "class Square(Shape):\n"
            "    def __init__(self, side):\n"
            "        self.side = side\n"
            "    def area(self):\n"
            "        return self.side ** 2\n\n"
            "class Triangle(Shape):\n"
            "    def __init__(self, base, height):\n"
            "        self.base = base\n"
            "        self.height = height\n"
            "    def area(self):\n"
            "        return 0.5 * self.base * self.height\n\n"
            "class Circle(Shape):\n"
            "    def __init__(self, radius):\n"
            "        self.radius = radius\n"
            "    def area(self):\n"
            "        return math.pi * self.radius ** 2\n\n"
            "def total_area(shapes):\n"
            "    \"\"\"Sum of areas across a list of Shape instances.\"\"\"\n"
            "    return sum(s.area() for s in shapes)\n\n"
            "shapes = [Square(4), Triangle(6, 8), Circle(3)]\n"
            "print(f'Total area: {total_area(shapes):.2f}')\n"
            "```"
        ),
    },
    {
        "file": "lectures/14-comprehensions.ipynb",
        "hint": "**Exercise 4**",
        "body": (
            "```python\n"
            "matrix = [[1, 2, 3],\n"
            "          [4, 5, 6],\n"
            "          [7, 8, 9]]\n\n"
            "# Transpose with a nested comprehension\n"
            "transposed = [[row[i] for row in matrix] for i in range(len(matrix[0]))]\n"
            "print('Transposed:', transposed)\n\n"
            "# Flatten the transposed matrix\n"
            "flat = [value for row in transposed for value in row]\n"
            "print('Flattened:', flat)\n\n"
            "# Alternative one-liner using zip:\n"
            "transposed_alt = list(map(list, zip(*matrix)))\n"
            "print('Transposed (via zip):', transposed_alt)\n"
            "```"
        ),
    },
    {
        "file": "lectures/16-decorators.ipynb",
        "hint": "**Exercise 4**",
        "body": (
            "```python\n"
            "from contextlib import contextmanager\n\n"
            "@contextmanager\n"
            "def database_connection(url):\n"
            "    \"\"\"Pretend to open and close a database connection.\"\"\"\n"
            "    print(f'Connecting to {url}...')\n"
            "    conn = {'url': url, 'queries': []}  # stand-in for a real connection\n"
            "    try:\n"
            "        yield conn\n"
            "    finally:\n"
            "        print(f'Closing connection to {url}. {len(conn[\"queries\"])} queries ran.')\n\n"
            "with database_connection('postgres://localhost/mydb') as conn:\n"
            "    conn['queries'].append('SELECT * FROM users')\n"
            "    conn['queries'].append('SELECT * FROM orders')\n"
            "    print(f'Running {len(conn[\"queries\"])} queries...')\n"
            "```"
        ),
    },
    {
        "file": "lectures/17-data-apis.ipynb",
        "hint": "**Exercise 4**",
        "body": (
            "```python\n"
            "import requests\n"
            "from pathlib import Path\n\n"
            "def download_dataset(url: str, filename: str, chunk_size: int = 8192) -> Path:\n"
            "    \"\"\"Stream `url` into `filename`. Returns the path on success, raises on failure.\"\"\"\n"
            "    path = Path(filename)\n"
            "    with requests.get(url, stream=True, timeout=30) as r:\n"
            "        r.raise_for_status()\n"
            "        with path.open('wb') as f:\n"
            "            for chunk in r.iter_content(chunk_size=chunk_size):\n"
            "                f.write(chunk)\n"
            "    return path\n\n"
            "# Example — JSON from the demo API\n"
            "p = download_dataset('https://jsonplaceholder.typicode.com/posts', 'posts.json')\n"
            "print(f'Downloaded {p.stat().st_size} bytes to {p}')\n"
            "p.unlink()  # clean up\n"
            "```"
        ),
    },
]


# ============================================================
# MAIN
# ============================================================
def apply_string_fixes() -> int:
    applied = 0
    for fix in STRING_FIXES:
        path = ROOT / fix["file"]
        nb = json.loads(path.read_text(encoding="utf-8"))
        changed = False
        for cell in nb["cells"]:
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            if fix["old"] in text:
                cell["source"] = text.replace(fix["old"], fix["new"]).splitlines(keepends=True)
                changed = True
        if changed:
            path.write_text(
                json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"fixed {fix['file']}: {fix['why']}")
            applied += 1
        else:
            print(f"skip  {fix['file']}: pattern not found - {fix['why'][:70]}")
    return applied


def apply_structural() -> int:
    applied = 0
    # 01 — remove Python 2-vs-3 section
    path = ROOT / "lectures/01-intro-python.ipynb"
    nb = json.loads(path.read_text(encoding="utf-8"))
    if fix_01_remove_py2_section(nb):
        path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("fixed 01: removed Python 2-vs-3 subsection (dead content since 2020)")
        applied += 1
    # 01 — remove duplicate Programming Structures
    nb = json.loads(path.read_text(encoding="utf-8"))
    if fix_01_remove_duplicate_programming_structures(nb):
        path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("fixed 01: removed duplicate 'Programming Structures' section")
        applied += 1
    # 09 — reorder transition bridges
    path = ROOT / "lectures/09-errors-debugging.ipynb"
    nb = json.loads(path.read_text(encoding="utf-8"))
    if fix_09_reorder_transition_bridges(nb):
        path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("fixed 09: reordered transition-bridge cells to precede content they introduce")
        applied += 1
    # 09 — uncomment else / finally examples
    nb = json.loads(path.read_text(encoding="utf-8"))
    if fix_09_uncomment_else_finally(nb):
        path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("fixed 09: uncommented else/finally blocks (previously orphan explanations)")
        applied += 1
    # strip <span></span> artifacts across all notebooks
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        nb = json.loads(p.read_text(encoding="utf-8"))
        if strip_span_artifacts(nb):
            p.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"fixed {p.relative_to(ROOT)}: stripped <span></span> HTML residue")
            applied += 1
    return applied


def apply_solutions() -> int:
    applied = 0
    for s in SOLUTIONS:
        path = ROOT / s["file"]
        if fix_fill_empty_solution(path, s["hint"], s["body"]):
            print(f"filled {s['file']}: Exercise 4 solution body")
            applied += 1
        else:
            print(f"skip   {s['file']}: no empty <details> block matching '{s['hint']}'")
    return applied


def main() -> None:
    s = apply_string_fixes()
    r = apply_structural()
    e = apply_solutions()
    print(f"\ndone — {s} string fixes, {r} structural fixes, {e} exercise solutions filled")


if __name__ == "__main__":
    main()

"""Apply the Tier-1 factual / typo / deprecated-API fixes from batch 2 of the
editorial audit (CONTENT_AUDIT_EDITORIAL_BATCH2.md).

Only unambiguous corrections — no pedagogical reorderings, no content
restructuring. Each fix is `(file, old, new, why)`.

Idempotent — re-running after a successful apply is a no-op.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

FIXES = [
    # ---------- 01-intro-python ----------
    {
        "file": "lectures/01-intro-python.ipynb",
        "old": "pythagorus",
        "new": "pythagoras",
        "why": "TYPO: Pythagoras, not Pythagorus.",
    },

    # ---------- 03-strings-files ----------
    {
        "file": "lectures/03-strings-files.ipynb",
        "old": "docs.python.org/2/",
        "new": "docs.python.org/3/",
        "why": "URL: pointed at Python 2 docs; swap for Python 3.",
    },

    # ---------- 04-git ----------
    {
        "file": "lectures/04-git.ipynb",
        "old": "recommanded",
        "new": "recommended",
        "why": "TYPO.",
    },
    {
        "file": "lectures/04-git.ipynb",
        "old": "Decentralized CVS (dcvs)",
        "new": "Distributed Version Control Systems (DVCS)",
        "why": "FACTUAL: there is no 'dcvs' project; the acronym is DVCS.",
    },

    # ---------- 05-containers ----------
    {
        "file": "lectures/05-containers.ipynb",
        "old": "help(voltage.sort())",
        "new": "help(voltage.sort)",
        "why": "CRITICAL: help() with () calls the method and asks for help on None (and mutates voltage as a side effect).",
    },

    # ---------- 06-flow-control ----------
    {
        "file": "lectures/06-flow-control.ipynb",
        "old": "x does not exceed 100",
        "new": "x does not exceed 70",
        "why": "FACTUAL: the condition tested is `x > 70`, not 100.",
    },

    # ---------- 07-functions ----------
    {
        "file": "lectures/07-functions.ipynb",
        "old": "PI = 3.14",
        "new": "from math import pi  # 3.141592653589793...",
        "why": "FACTUAL: PI = 3.14 is embarrassing for a math/physics/eng course; use math.pi.",
    },

    # ---------- 08-recursion-lambda ----------
    {
        "file": "lectures/08-recursion-lambda.ipynb",
        "old": "F(n)=F(n-1)+F(n-2) for \\quad  n\\ge2",
        "new": "F(n)=F(n-1)+F(n-2) \\quad \\text{for } n\\ge 2",
        "why": "LATEX: `for` inside math mode renders as italic f-o-r.",
    },

    # ---------- 09-errors-debugging ----------
    {
        "file": "lectures/09-errors-debugging.ipynb",
        "old": "<code>IOError</code>",
        "new": "<code>FileNotFoundError</code>",
        "why": "CURRENCY: IOError is an alias for OSError since Python 3.3; modern code catches FileNotFoundError.",
    },
    {
        "file": "lectures/09-errors-debugging.ipynb",
        "old": "technical not necessary",
        "new": "technically not necessary",
        "why": "TYPO.",
    },

    # ---------- 11-numpy-2 ----------
    {
        "file": "lectures/11-numpy-2.ipynb",
        "old": "mask = (range_arr > 5) * (range_arr < 7.5)",
        "new": "mask = (range_arr > 5) & (range_arr < 7.5)",
        "why": "IDIOM: `*` for boolean AND works by coincidence; `&` is the canonical NumPy form.",
    },

    # ---------- 12-matplotlib ----------
    {
        "file": "lectures/12-matplotlib.ipynb",
        "old": "ax = Axes3D(fig)",
        "new": "ax = fig.add_subplot(111, projection='3d')",
        "why": "DEPRECATED: Axes3D(fig) is wrong since matplotlib 3.4.",
    },

    # ---------- 14-comprehensions ----------
    {
        "file": "lectures/14-comprehensions.ipynb",
        "old": "divisible by both 3 and 5 (i.e., FizzBuzz numbers)",
        "new": "divisible by both 3 and 5",
        "why": "FACTUAL: FizzBuzz uses OR, not AND. Dropping the misleading parenthetical.",
    },

    # ---------- 17-data-apis ----------
    {
        "file": "lectures/17-data-apis.ipynb",
        "old": 'requests.get("https://jsonplaceholder.typicode.com/users/1")',
        "new": 'requests.get("https://jsonplaceholder.typicode.com/users/1", timeout=10)',
        "why": "SAFETY: requests without timeout can hang the kernel on a slow endpoint.",
    },
    {
        "file": "lectures/17-data-apis.ipynb",
        "old": "config = tomllib.load(io.BytesIO(toml_string.encode()))",
        "new": "config = tomllib.loads(toml_string)",
        "why": "IDIOM: `tomllib.loads` works on strings directly since Python 3.11.",
    },

    # ---------- supplements/lab-prerequisites ----------
    {
        "file": "supplements/lab-prerequisites.ipynb",
        "old": "ML-course/master",
        "new": "AIRINA-Labs/python-for-science",
        "why": "WRONG REPO: ML-course is a different course; fix the clone URL.",
    },
    {
        "file": "supplements/lab-prerequisites.ipynb",
        "old": "Python 3.10 or later",
        "new": "Python 3.13 (3.11+ will also work)",
        "why": "CURRENCY: course targets Python 3.13.",
    },
    {
        "file": "supplements/lab-prerequisites.ipynb",
        "old": "python=3.10",
        "new": "python=3.13",
        "why": "CURRENCY: course targets Python 3.13.",
    },

    # ---------- supplements/lab-0 ----------
    {
        "file": "supplements/lab-0.ipynb",
        "old": 'Image("images\\logo-python.png")',
        "new": 'Image("images/logo-python.png")',
        "why": "PORTABILITY: Windows backslash fails silently on macOS/Linux.",
    },
    {
        "file": "supplements/lab-0.ipynb",
        "old": "print s",
        "new": "print(s)",
        "why": "PY2: `print s` is Python 2 syntax; Python 3 requires parens.",
    },

    # ---------- supplements/challenge-2 ----------
    {
        "file": "supplements/challenge-2.ipynb",
        "old": "raw_input",
        "new": "input",
        "why": "PY2: raw_input was removed in Python 3.0.",
    },

    # ---------- supplements/challenge-1 ----------
    {
        "file": "supplements/challenge-1.ipynb",
        "old": "English words into French/.",
        "new": "English words into French.",
        "why": "TYPO: stray slash before period.",
    },
]


def apply(fix) -> bool:
    path = ROOT / fix["file"]
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = False
    for cell in nb["cells"]:
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        if fix["old"] in text:
            new_text = text.replace(fix["old"], fix["new"])
            cell["source"] = new_text.splitlines(keepends=True)
            changed = True
    if changed:
        path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def main() -> None:
    applied = 0
    skipped = 0
    for fix in FIXES:
        if apply(fix):
            print(f"fixed {fix['file']}: {fix['why']}")
            applied += 1
        else:
            skipped += 1
            print(f"skip  {fix['file']}: pattern not found - {fix['why']}")
    print(f"done - {applied}/{len(FIXES)} fixes applied, {skipped} skipped (already fixed or drift)")


if __name__ == "__main__":
    main()

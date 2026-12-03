"""Apply the 11 clear factual fixes from CONTENT_AUDIT_EDITORIAL.md.

Each fix is a (notebook, old, new) tuple. The 'old' string must exist in a cell;
if not found, the fix is reported skipped (idempotent).
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

FIXES = [
    # 1. 02-variables cell 28 — Python identifiers cannot start with $
    {
        "file": "lectures/02-variables.ipynb",
        "old": "Can start with <code>_</code>, letter, or <code>$</code>",
        "new": "Can start with <code>_</code> or a letter (any Unicode letter, since PEP 3131). <code>$</code> is <b>not</b> a valid identifier character in Python",
        "why": "FACTUAL: Python identifiers cannot start with $ (that's PHP/JavaScript).",
    },
    # 2. 02-variables cell 28 — 33 keywords is outdated; Python 3.13 has 35
    {
        "file": "lectures/02-variables.ipynb",
        "old": "Python's 33 Reserved Keywords",
        "new": "Python's 35 Reserved Keywords (as of 3.13 — run <code>len(keyword.kwlist)</code> to check)",
        "why": "CURRENCY: 33 is a Python 3.9-era count. Python 3.13 has 35.",
    },
    # 3. 02-variables cell 97 — ^ is bitwise XOR, not logical
    {
        "file": "lectures/02-variables.ipynb",
        "old": "Logical XOR",
        "new": "Bitwise XOR (coincides with logical XOR for booleans)",
        "why": "FACTUAL: ^ is bitwise XOR in Python; it just happens to work on booleans because bool subclasses int.",
    },
    # 4. 02-variables cell 34 — del x removes the name, not the object
    {
        "file": "lectures/02-variables.ipynb",
        "old": "After executing <code>del x</code>, the variable <code>x</code> will no longer exist in the current scope.",
        "new": "<code>del x</code> removes the <b>name binding</b> <code>x</code> from the current scope — the object it referred to is garbage-collected only if no other name still refers to it.",
        "why": "FACTUAL: del removes the binding, not the object directly.",
    },
    # 5. 02-variables cell 80 — bool is a subclass of int, not coerced
    {
        "file": "lectures/02-variables.ipynb",
        "old": "`True` is coerced to `1` and `False` to `0` in numeric operations.",
        "new": "`bool` is a subclass of `int` in Python, so `True` *is* `1` and `False` *is* `0` wherever an int is expected — no coercion needed (`isinstance(True, int)` returns `True`).",
        "why": "FACTUAL: bool subclasses int; not a coercion.",
    },
    # 6. 00-shell cell 26 — UTF-8 bytes per character
    {
        "file": "lectures/00-shell.ipynb",
        "old": "Each character in a text file typically takes up one byte of disk space",
        "new": "For ASCII text each character is one byte; UTF-8 encodes non-ASCII characters in 2–4 bytes, so <code>wc -c</code> (bytes) and <code>wc -m</code> (characters) can differ",
        "why": "FACTUAL: one-byte-per-char is only true for ASCII.",
    },
    # 7. 10-numpy-1 typos
    {
        "file": "lectures/10-numpy-1.ipynb",
        "old": "Regressoin",
        "new": "Regression",
        "why": "TYPO.",
    },
    {
        "file": "lectures/10-numpy-1.ipynb",
        "old": "Tyr a few examples",
        "new": "Try a few examples",
        "why": "TYPO.",
    },
    {
        "file": "lectures/10-numpy-1.ipynb",
        "old": "On the Other Hand (OTHO)",
        "new": "On the Other Hand (OTOH)",
        "why": "TYPO.",
    },
    # 8. 10-numpy-1 — np.vectorize caveat
    {
        "file": "lectures/10-numpy-1.ipynb",
        "old": "To get a vectorized version of Theta we can use the Numpy function vectorize. In many cases it can automatically vectorize",
        "new": "To get an array-friendly version of Theta we can wrap it with <code>np.vectorize</code>. One honest caveat: <code>np.vectorize</code> is a convenience, <b>not</b> a performance boost — it's a Python-level for-loop under the hood. For speed, rewrite the function in terms of array operations (next cell). In many cases it can automatically vectorize",
        "why": "TEACHING: np.vectorize is not actually vectorized; this matters at L3+.",
    },
    # 9. 15-pandas cell 18 — broken nested <a> tags
    {
        "file": "lectures/15-pandas.ipynb",
        "old": "(<a href=\"10-numpy-1.html\"><a href=\"01-intro-python.html\">Lecture 1</a>0</a>)",
        "new": "(<a href=\"10-numpy-1.html\">Lecture 10</a>)",
        "why": "BROKEN MARKUP: nested <a> tags producing corrupt output.",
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
    for fix in FIXES:
        if apply(fix):
            print(f"fixed {fix['file']}: {fix['why']}")
            applied += 1
        else:
            print(f"skip  {fix['file']}: pattern not found (already fixed or drift)")
    print(f"done — {applied}/{len(FIXES)} fixes applied")


if __name__ == "__main__":
    main()

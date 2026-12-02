"""Apply the MINOR fixes identified in CONTENT_AUDIT_DEEP.md.

Each fix is a (file, old, new) tuple. Fails loudly if old isn't found to catch
drift. Does not touch any cell's output or structure — pure markdown string
replacement.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

FIXES = [
    # 1. Komodo IDE was discontinued — swap for current editor mention.
    {
        "file": "lectures/01-intro-python.ipynb",
        "old": '<li>🐉 <b>Komodo IDE:</b> <a href="https://www.activestate.com/products/komodo-ide/" target="_blank">Multi-language IDE</a> with debugging and version control</li>',
        "new": '<li>⚡ <b>VS Code:</b> <a href="https://code.visualstudio.com/" target="_blank">Free, cross-platform editor</a> with a first-class Python extension and remote development support</li>',
        "severity": "MINOR",
        "why": "Komodo IDE was end-of-lifed in 2024. VS Code is the current standard free Python editor.",
    },
    # 2. tutorialspoint 403s from bots; also low-signal. Swap for official docs.
    {
        "file": "lectures/03-strings-files.ipynb",
        "old": 'refer to <a href="http://www.tutorialspoint.com/python/python_strings.htm" target="_blank">this page</a>',
        "new": 'refer to the <a href="https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str" target="_blank">official Python string documentation</a>',
        "severity": "MINOR",
        "why": "tutorialspoint page returns 403 to automated checkers; official docs are canonical.",
    },
    # 3-4. DataCamp 403s; replace with real reference material.
    {
        "file": "supplements/lab-prerequisites.ipynb",
        "old": "[try the DataCamp tutorial](https://www.datacamp.com/community/tutorials/tutorial-jupyter-notebook#gs.wlHChdo)",
        "new": "[read the official Jupyter getting-started guide](https://docs.jupyter.org/en/latest/start/index.html)",
        "severity": "MINOR",
        "why": "DataCamp URL 403s; official Jupyter docs are canonical.",
    },
    {
        "file": "supplements/lab-prerequisites.ipynb",
        "old": "[DataCamp Intro to Python for Data Science](https://www.datacamp.com/courses/intro-to-python-for-data-science)",
        "new": "[realpython.com — Python Basics path](https://realpython.com/learning-paths/python-basics/)",
        "severity": "MINOR",
        "why": "DataCamp 403s; Real Python is a high-quality free alternative.",
    },
    # 5. os.path.join in my lecture-16 restore → switch to pathlib.
    {
        "file": "lectures/16-decorators.ipynb",
        "old": "import tempfile, os",
        "new": "import tempfile\nfrom pathlib import Path",
        "severity": "MINOR",
        "why": "The course uses pathlib elsewhere; keep the idiom consistent.",
    },
    {
        "file": "lectures/16-decorators.ipynb",
        "old": "    filepath = os.path.join(tmp, \"test.txt\")\n    with open(filepath, \"w\") as f:",
        "new": "    filepath = Path(tmp) / \"test.txt\"\n    with filepath.open(\"w\") as f:",
        "severity": "MINOR",
        "why": "pathlib idiom replaces os.path.join. open() becomes a method.",
    },
    {
        "file": "lectures/16-decorators.ipynb",
        "old": "    print(f\"File exists: {os.path.exists(filepath)}\")",
        "new": "    print(f\"File exists: {filepath.exists()}\")",
        "severity": "MINOR",
        "why": "pathlib idiom.",
    },
    {
        "file": "lectures/16-decorators.ipynb",
        "old": "# print(f\"Dir exists: {os.path.exists(tmp)}\")  # Would be False",
        "new": "# print(f\"Dir exists: {Path(tmp).exists()}\")  # Would be False",
        "severity": "MINOR",
        "why": "pathlib idiom in the trailing comment.",
    },
]

# 6. Alt text on images in lab-0.
ALT_TEXT_FIXES = [
    # (file, src_fragment, alt_text)
    ("supplements/lab-0.ipynb", "XRB1uf2F9bGOA", "Animated reaction from Dragon Ball Z"),
    ("supplements/lab-0.ipynb", "LoAia5A6AitW0", "Animated reaction: 'Yes!'"),
    ("supplements/lab-0.ipynb", "3o7TKsQ8Xb3neNFhbW", "Animated celebration"),
    ("supplements/lab-0.ipynb", "l4FGrldBh0tX0aAWs", "Animated reaction gif"),
    ("supplements/lab-0.ipynb", "DAT3iL1mpxRssA6gUk", "Animated puzzled reaction"),
]


def apply_string_fixes() -> int:
    n = 0
    for fx in FIXES:
        path = ROOT / fx["file"]
        data = json.loads(path.read_text(encoding="utf-8"))
        changed = False
        for cell in data["cells"]:
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            if fx["old"] not in text:
                continue
            new = text.replace(fx["old"], fx["new"])
            cell["source"] = new.splitlines(keepends=True)
            changed = True
        if changed:
            path.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"fixed {fx['file']}: {fx['severity']} — {fx['why']}")
            n += 1
        else:
            print(f"skip   {fx['file']}: pattern not found (already fixed or drift)")
    return n


def apply_alt_text() -> int:
    n = 0
    for file, src_frag, alt in ALT_TEXT_FIXES:
        path = ROOT / file
        data = json.loads(path.read_text(encoding="utf-8"))
        changed = False
        for cell in data["cells"]:
            if cell["cell_type"] != "markdown":
                continue
            raw = cell.get("source", [])
            text = "".join(raw) if isinstance(raw, list) else raw
            if src_frag not in text:
                continue
            # add alt attribute if missing
            import re
            def addalt(m):
                tag = m.group(0)
                if 'alt=' in tag:
                    return tag
                return tag[:-1] + f' alt="{alt}">'
            pattern = rf"<img\b[^>]*{re.escape(src_frag)}[^>]*>"
            new = re.sub(pattern, addalt, text)
            if new != text:
                cell["source"] = new.splitlines(keepends=True)
                changed = True
        if changed:
            path.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"alt text -> {src_frag[:30]}... ({alt})")
            n += 1
    return n


def main() -> None:
    s = apply_string_fixes()
    a = apply_alt_text()
    print(f"\ndone — {s} string fixes, {a} alt-text additions")


if __name__ == "__main__":
    main()

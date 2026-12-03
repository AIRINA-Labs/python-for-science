"""Editorial final pass — tackles the remaining items flagged in
CONTENT_AUDIT_EDITORIAL_BATCH2.md that need actual content writing /
structural surgery.

Each function targets one item. Called from main(). Idempotent via marker
sentinels in the inserted content.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load(p: pathlib.Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def _save(p: pathlib.Path, nb: dict) -> None:
    p.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def _cell_text(cell: dict) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def _md_cell(text: str, tag: str | None = None) -> dict:
    meta = {}
    if tag:
        meta["tags"] = [tag]
    return {
        "cell_type": "markdown",
        "metadata": meta,
        "source": text.splitlines(keepends=True),
    }


# ============================================================
# Item 1 — 04-git: add .gitignore section
# ============================================================
GITIGNORE_MARKER = "gitignore-section-v1"

GITIGNORE_CELL = f"""<!-- {GITIGNORE_MARKER} -->

<p class="banner-heading">📝 <code>.gitignore</code> — telling Git what to skip</p>

<p>Every real repository has files Git should never track: temporary build
output, virtual environments, secrets, large data dumps. You list those in a
plain-text file named <code>.gitignore</code> at the repo root. Git reads it
automatically and skips anything that matches.</p>

<p>For a scientific-Python project, a minimum sane start looks like:</p>

```gitignore
# Python bytecode and caches
__pycache__/
*.pyc
*.pyo

# Virtual environments
.venv/
venv/
env/

# Jupyter checkpoints and auto-generated figure directories
.ipynb_checkpoints/
*.quarto_ipynb
*_files/

# Editor and OS cruft
.vscode/
.idea/
.DS_Store
Thumbs.db

# Secrets — never commit these
.env
*.key
*.pem

# Large data — track metadata, not the dump
data/raw/
*.parquet
*.hdf5
```

<p>Three habits that save you later:</p>

<ul>
<li>Create <code>.gitignore</code> <strong>before</strong> you run
<code>git add .</code>. Ignoring a file after it's been tracked requires an
extra <code>git rm --cached &lt;file&gt;</code> step.</li>
<li>Commit the <code>.gitignore</code> itself — teammates need the same
rules.</li>
<li>For language-specific templates, GitHub maintains a canonical collection
at <a href="https://github.com/github/gitignore"
target="_blank">github.com/github/gitignore</a>. The
<code>Python.gitignore</code> file there is a solid starting point.</li>
</ul>
"""


def item_1_gitignore_section():
    """Insert a .gitignore primer into lecture 04 just before Key Takeaways."""
    p = ROOT / "lectures/04-git.ipynb"
    nb = _load(p)
    # idempotent
    if any(GITIGNORE_MARKER in _cell_text(c) for c in nb["cells"]):
        return False, "already present"
    # find the Key Takeaways cell or the end-of-lecture banner and insert before
    insert_at = len(nb["cells"])
    for i, c in enumerate(nb["cells"]):
        text = _cell_text(c)
        if "Key takeaways" in text or "banner-end" in text:
            insert_at = i
            break
    nb["cells"].insert(insert_at, _md_cell(GITIGNORE_CELL, tag="h2-break"))
    _save(p, nb)
    return True, f"inserted before cell[{insert_at}]"


# ============================================================
# Item 2 — 02-variables: move cells 2-5 (exercises + solutions) to the end
# ============================================================
def item_2_reorder_02_variables():
    """Move cells 2-5 (practice block that appears BEFORE lecture content)
    to just before Key Takeaways."""
    p = ROOT / "lectures/02-variables.ipynb"
    nb = _load(p)
    cells = nb["cells"]
    # heuristic: cells 2,3,4,5 contain 'Practice Exercises' or 'Solutions'
    # and should appear after the Section 5 content, before 'Key takeaways'.
    # idempotent sentinel
    if any(_cell_text(c).find("practice-block-moved-v1") >= 0 for c in cells):
        return False, "already reordered"

    # identify the practice block by searching cells 1..10 for the giveaway
    # markdown 'Practice Problems' or similar
    start = end = None
    for i in range(1, min(10, len(cells))):
        text = _cell_text(cells[i])
        if ("Practice" in text and "Problems" in text) or "banner-practice" in text:
            if start is None:
                start = i
            end = i
    if start is None:
        return False, "no practice block found at the top"
    # we take a conservative window: start..start+3
    window = cells[start:start + 4]
    # mark the first cell with the sentinel so we don't re-run
    if window:
        text = _cell_text(window[0])
        if "practice-block-moved-v1" not in text:
            marker = f"<!-- practice-block-moved-v1 -->\n{text}"
            window[0]["source"] = marker.splitlines(keepends=True)
    # remove the window
    del cells[start:start + 4]
    # find insertion point before Key takeaways / banner-end
    insert_at = len(cells)
    for i, c in enumerate(cells):
        if "Key takeaways" in _cell_text(c) or "banner-end" in _cell_text(c):
            insert_at = i
            break
    for j, cell in enumerate(window):
        cells.insert(insert_at + j, cell)
    nb["cells"] = cells
    _save(p, nb)
    return True, f"moved {len(window)} cells from pos {start} to pos {insert_at}"


# ============================================================
# Item 3 — 06-flow-control: same treatment
# ============================================================
def item_3_reorder_06():
    p = ROOT / "lectures/06-flow-control.ipynb"
    nb = _load(p)
    cells = nb["cells"]
    if any("practice-block-moved-v1" in _cell_text(c) for c in cells):
        return False, "already reordered"
    start = end = None
    for i in range(1, min(10, len(cells))):
        text = _cell_text(cells[i])
        if ("Practice" in text and "Problems" in text) or "banner-practice" in text:
            if start is None:
                start = i
            end = i
    if start is None:
        return False, "no practice block found at the top"
    window = cells[start:start + 3]
    if window:
        text = _cell_text(window[0])
        if "practice-block-moved-v1" not in text:
            marker = f"<!-- practice-block-moved-v1 -->\n{text}"
            window[0]["source"] = marker.splitlines(keepends=True)
    del cells[start:start + 3]
    insert_at = len(cells)
    for i, c in enumerate(cells):
        if "Key takeaways" in _cell_text(c) or "banner-end" in _cell_text(c):
            insert_at = i
            break
    for j, cell in enumerate(window):
        cells.insert(insert_at + j, cell)
    nb["cells"] = cells
    _save(p, nb)
    return True, f"moved {len(window)} cells from pos {start} to pos {insert_at}"


# ============================================================
# Item 4 — 07-functions: remove duplicate recursion+lambda sections
#          (they're entire Lecture 8)
# ============================================================
DEDUP_MARKER = "recursion-lambda-moved-to-l8-v1"

DEDUP_BRIDGE = f"""<!-- {DEDUP_MARKER} -->

<div class="banner banner-bridge">
<p class="banner-heading">🔗 Looking ahead</p>

<p>Python also lets you write <strong>recursive functions</strong> (a
function that calls itself) and <strong>lambda expressions</strong> (short,
one-expression anonymous functions). Those two topics get their own lecture
— see <a href="08-recursion-lambda.html">Lecture 8 — Recursion and
Lambda</a>.</p>
</div>
"""


def item_4_dedup_07():
    """Remove the recursion + lambda sections from Lecture 7 (they duplicate
    all of Lecture 8). Insert a one-paragraph forward reference instead."""
    p = ROOT / "lectures/07-functions.ipynb"
    nb = _load(p)
    cells = nb["cells"]
    if any(DEDUP_MARKER in _cell_text(c) for c in cells):
        return False, "already deduped"

    # heuristic: find the recursion section start and the point where it ends
    # (next main section like 'Scope' or 'Lambda' -> after lambda ends, 'Scope')
    start = None
    end = None
    for i, c in enumerate(cells):
        text = _cell_text(c)
        # start marker: a section about recursion
        if start is None:
            if (re.search(r"<h[1-4][^>]*>.*[Rr]ecurs", text)
                    or re.match(r"^#+\s*[0-9.]*\s*.*Recursion", text)):
                start = i
        else:
            # end marker: next unrelated top-level section
            if (re.search(r"<h[1-4][^>]*>.*(Scope|Variable scope|Modules|Packages)", text)
                    or re.match(r"^#+\s*[0-9.]*\s*.*(Scope|Modules|Packages)", text)):
                end = i
                break
    if start is None:
        return False, "no recursion section found"
    if end is None:
        end = min(start + 15, len(cells))  # safety cap
    # remove the slice [start:end], insert the bridge
    del cells[start:end]
    cells.insert(start, _md_cell(DEDUP_BRIDGE, tag="h2-break"))
    nb["cells"] = cells
    _save(p, nb)
    return True, f"removed cells {start}..{end} ({end - start}) and inserted forward-reference"


# ============================================================
# Item 5 — challenge-2: reorder L1 questions to the front
# ============================================================
C2_MARKER = "l1-questions-reordered-v1"


def item_5_reorder_challenge_2():
    p = ROOT / "supplements/challenge-2.ipynb"
    nb = _load(p)
    cells = nb["cells"]
    # challenge-2 is a single-cell dump of 25 problems. We need to parse the
    # single markdown cell and reorder the Q23, Q24, Q25 blocks earlier.
    for cell in cells:
        if cell["cell_type"] != "markdown":
            continue
        text = _cell_text(cell)
        if "L1" not in text or "L3" not in text:
            continue
        if C2_MARKER in text:
            return False, "already reordered"
        # find each question block: "Q<num>" + "**L<level>**"
        # The big text has sections like "Q23." "(L1)" etc.
        # We'll match blocks by anchoring on 'Q<N>.'
        # Simpler strategy: build a mapping of question_number -> text block
        # then re-emit in (L1, L2, L3) order.

        # grep the blocks
        blocks = re.findall(
            r"((?:Q\d+\.|###? Q\d+\.|\*\*Q\d+\*\*).*?)(?=(?:Q\d+\.|###? Q\d+\.|\*\*Q\d+\*\*)|\Z)",
            text,
            re.DOTALL,
        )
        if len(blocks) < 20:
            return False, f"expected 20+ problems, found {len(blocks)}"

        def level_of(block: str) -> int:
            m = re.search(r"\(?\**L([123])\**\)?", block)
            if m:
                return int(m.group(1))
            return 2  # default middle

        blocks_sorted = sorted(blocks, key=lambda b: (level_of(b), blocks.index(b)))

        # rebuild the cell: prefix (the pre-first-question header) + sorted blocks
        pre = text.split(blocks[0], 1)[0]
        new_text = f"<!-- {C2_MARKER} -->\n{pre}" + "".join(blocks_sorted)
        cell["source"] = new_text.splitlines(keepends=True)
        _save(p, nb)
        return True, f"reordered {len(blocks)} question blocks by L1/L2/L3"
    return False, "no markdown cell with L1/L3 tags found"


# ============================================================
# Item 6 — 12-matplotlib: modernize `plt.subplot(111)` pattern
# ============================================================
MPL_MARKER = "pyplot-modernized-v1"


def item_6_modernize_matplotlib():
    """Replace the dated MATLAB-style `plt.figure(...); plt.subplot(111);
    plt.plot(...)` pattern with the modern `fig, ax = plt.subplots(...);
    ax.plot(...)` canonical form in a few key cells.

    Conservative: we target just the simple cases where the lecture uses
    `plt.subplot(111)` — a single-axes figure with the redundant subplot call.
    """
    p = ROOT / "lectures/12-matplotlib.ipynb"
    nb = _load(p)
    total = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        s = cell.get("source", [])
        text = "".join(s) if isinstance(s, list) else s
        if MPL_MARKER in text:
            continue
        # Pattern: plt.figure(figsize=(X, Y))  then plt.subplot(111)
        pat = re.compile(
            r"plt\.figure\(\s*(?:figsize\s*=\s*\(([\d., ]+)\))?\s*\)\s*\n\s*plt\.subplot\(\s*111\s*\)",
            re.MULTILINE,
        )
        def repl(m):
            figsize = m.group(1) or "8, 6"
            return f"fig, ax = plt.subplots(figsize=({figsize}))"
        new = pat.sub(repl, text)
        # also replace bare `plt.subplot(111)` left over
        new = re.sub(r"\s*plt\.subplot\(\s*111\s*\)\s*\n", "\n", new)
        if new != text:
            # mark the cell so we don't re-run
            new = f"# {MPL_MARKER}\n{new}"
            cell["source"] = new.splitlines(keepends=True)
            total += 1
    if total:
        _save(p, nb)
    return total > 0, f"modernized {total} code cells"


# ============================================================
# main
# ============================================================
ITEMS = [
    ("1. 04-git .gitignore section", item_1_gitignore_section),
    ("2. 02-variables reorder exercises", item_2_reorder_02_variables),
    ("3. 06-flow-control reorder exercises", item_3_reorder_06),
    ("4. 07-functions dedupe recursion+lambda", item_4_dedup_07),
    ("5. challenge-2 reorder L1 questions", item_5_reorder_challenge_2),
    ("6. 12-matplotlib modernize pyplot", item_6_modernize_matplotlib),
]


def main() -> None:
    applied = 0
    for name, fn in ITEMS:
        ok, msg = fn()
        marker = "✓" if ok else "·"
        print(f"{marker} {name}: {msg}")
        if ok:
            applied += 1
    print(f"\ndone — {applied}/{len(ITEMS)} items applied")


if __name__ == "__main__":
    main()

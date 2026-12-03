"""Editorial batch 3 — re-scope L01.

The audit found L01 contained full sections on:
  - Containers (lists, dicts, 2.1 basic structures)
  - Pandas DataFrames
  - Python syntax (variables, conditional, functions)
  - Scientific computing (NumPy arrays, matplotlib, SciPy)

All of this belongs in L05 / L06 / L07 / L10 / L11 / L12 / L15. Delete
the 85 cells spanning that scope creep, replace them with a single
"this lecture closes here; those topics get dedicated lectures" cell,
and update the learn-block to match what the lecture now actually
delivers.

Deleted range: from the first "📋 2.1 basic structures / Lists" banner
through the last NumPy operation cell (just before the "In other
notebooks that are fully developed on this topic..." wrap).

Idempotent via <!-- batch3:scope-pivot-v1 --> sentinel.
"""

from __future__ import annotations
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
NB_PATH = ROOT / "lectures" / "01-intro-python.ipynb"
SENTINEL = "batch3:scope-pivot-v1"

START_SIG = "📋 <b>2.1 basic structures</b>"
END_SIG_BEFORE = "In other notebooks that are fully developed on this topic"
# ^ we delete UP TO but NOT INCLUDING the cell containing this.

REPLACEMENT_BODY = f"""<!-- {SENTINEL} -->
<div class="banner banner-bridge">
<p class="banner-heading">🧭 Where we stop and what comes next</p>

You now have Python as a running language: the interpreter, Jupyter, a REPL, variables with types, and an intuition for what "running code" means. That is the whole job of Lecture 1.

The topics an introduction often tries to cover in one sitting — containers, control flow, functions, NumPy, Matplotlib, pandas — are deliberately out of scope here. Each gets its own lecture, with room to do it properly:

| What                              | Lecture |
|-----------------------------------|---------|
| Variables, types, assignment      | **L02** |
| Strings and files                 | **L03** |
| Lists, tuples, dicts, sets        | **L05** |
| `if` / `for` / `while`            | **L06** |
| Functions, modules, packages      | **L07** |
| NumPy arrays and vectorization    | **L10 – L11** |
| Plotting with Matplotlib          | **L12** |
| Pandas and DataFrames             | **L15** |

L02 picks up next: the type system you just met informally, treated rigorously.

</div>
"""


def cell_text(cell: dict) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def make_markdown_cell(body: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": body.splitlines(keepends=True),
    }


def update_learn_block(nb: dict) -> bool:
    """Trim the learn-block bullets to match the new scope."""
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        text = cell_text(cell)
        if 'class="learn-block"' not in text or "learn-list-v1" not in text:
            continue
        if "batch3:learn-v1" in text:
            return False  # already done

        # Replace the body between <ul class="learn-list"> ... </ul>
        import re
        new_list = (
            '<ul class="learn-list">\n'
            '<li>Launch Python from the shell, in Jupyter, and via a script.</li>\n'
            '<li>Use the Python REPL to evaluate expressions and inspect values.</li>\n'
            '<li>Recognise the primitive types (<code>int</code>, <code>float</code>, <code>bool</code>, <code>str</code>) and when Python converts between them.</li>\n'
            '<li>Read and write basic Python statements with correct indentation and comments.</li>\n'
            '<li>Know which later lecture covers each major topic you will meet.</li>\n'
            '</ul>'
        )
        new_text = re.sub(
            r'<ul class="learn-list">.*?</ul>',
            new_list,
            text,
            count=1,
            flags=re.DOTALL,
        )
        # Add our sentinel
        new_text = new_text.replace("<!-- learn-list-v1 -->", "<!-- learn-list-v1 batch3:learn-v1 -->")
        if new_text != text:
            cell["source"] = new_text.splitlines(keepends=True)
            return True
    return False


def main() -> None:
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    original_count = len(nb["cells"])

    if any(SENTINEL in cell_text(c) for c in nb["cells"]):
        print(f"L01 already carries sentinel — skipping (idempotent). {original_count} cells.")
        return

    # Locate deletion bounds
    start_idx = None
    end_idx = None  # exclusive — first cell to KEEP
    for i, c in enumerate(nb["cells"]):
        text = cell_text(c)
        if start_idx is None and START_SIG in text:
            start_idx = i
        if start_idx is not None and END_SIG_BEFORE in text:
            end_idx = i
            break

    if start_idx is None:
        print("START signature not found — aborting.")
        return
    if end_idx is None:
        print("END signature not found — aborting.")
        return

    print(f"Deletion range: cells {start_idx}..{end_idx-1} ({end_idx - start_idx} cells)")

    # Delete the range, insert the replacement at the same position
    before = nb["cells"][:start_idx]
    after = nb["cells"][end_idx:]
    replacement = [make_markdown_cell(REPLACEMENT_BODY)]
    nb["cells"] = before + replacement + after

    # Trim the learn-block
    learn_updated = update_learn_block(nb)

    NB_PATH.write_text(
        json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"L01: {original_count} → {len(nb['cells'])} cells "
          f"({end_idx - start_idx} deleted, 1 added, learn-block {'updated' if learn_updated else 'unchanged'})")


if __name__ == "__main__":
    main()

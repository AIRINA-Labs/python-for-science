"""Editorial batch 2 — de-duplicate L10 ↔ L11.

L11's TOC repeats L10 verbatim on: NumPy arrays intro, imports,
indexing/accessing, reshaping, fancy indexing, array math, basic
data types, and the full broadcasting walk-through (with the 5-rule
statement copy-pasted). Delete the duplicate content and replace the
opener with a strong 'building on L10' cell that enumerates what's
assumed.

Preserved (the actual Part-2 material):
  - File I/O with `np.loadtxt` / `savetxt`
  - `%timeit` performance comparison (NumPy vs list)
  - Vectorization via `np.vectorize` + Heaviside example
  - The outer-product application of broadcasting (novel vs L10)
  - Appendix inserts added in Batch 1 (linalg + aggregations)

Idempotent via a sentinel on the new opener cell. Target cells are
identified by first-line signatures rather than by index, so the
script is robust to the Batch-1 insertions that shifted indices.
"""

from __future__ import annotations
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
NB_PATH = ROOT / "lectures" / "11-numpy-2.ipynb"
SENTINEL = "batch2:l11-building-on-l10-v1"

# ----- signatures of cells to delete (exact substring match on first 120 chars) -----
DELETE_SIGS = [
    # Accessing/modifying header + reshaping 4-cell block
    "### 🧩 Accessing and modifying array elements in NumPy",
    "### Reshaping of arrays",
    "grid = np.arange(1, 10).reshape((3, 3))",
    "> **Try**: Note that for this to work, the size of the initial array must match",

    # Fancy indexing re-teach (header + 11 cells)
    "### Fancy indexing",
    "twenty = (np.arange(4 * 5)).reshape(4, 5)",
    "row_indices = [1, 2, 3]",
    "col_indices = [1, 2, -1]",
    "We can also use index **masks**",
    "# 1D array of random integers",
    "# mask has to be of the same shape",
    "This feature is very useful to conditionally select",
    "range_arr = np.arange(0, 10, 0.5)",
    "mask = (range_arr > 5) & (range_arr < 7.5)",
    "range_arr[mask]",
    "### Exercise:",

    # Array math re-teach (header + 5 cells)
    "## Array math",
    "We instead use the ``dot`` function",
    "You can explore the complete collection of NumPy",

    # Data types re-teach (2 cells)
    "## Data Types",
    "### 🧩 Data types for NumPy arrays (`ndarray`)",

    # Broadcasting mechanics re-teach (cells 54–62, keep outer product below)
    "## Broadcasting",
    "For example, suppose that we want to add a constant vector to each row of a matrix",
    "when the matrix ``x`` is very large, computing an explicit l",
    "Numpy broadcasting allows us to perform this computation without actually creati",
    "The line ``y = x + v`` works even though ``x`` has shape",
]

# Code cells with x+v broadcasting demo repeated 3x — delete the first two, keep context.
DELETE_CODE_FRAGS = [
    "# We will add the vector v to each row of the matrix x,",
]

# ----- Replacement opener cell (sits right after 'Part 2 picks up' banner) -----
OPENER_BODY = f"""<!-- {SENTINEL} -->
### Assumed from Lecture 10

To keep Part 2 focused on what is new, we assume the following from Part 1 and do not re-teach them:

- **Array creation** (`np.array`, `np.zeros`, `np.ones`, `np.arange`, `np.linspace`), **dtype**, **shape**, and `reshape`.
- **Element access and slicing**: `a[i, j]`, `a[:, 0]`, negative indices, `a[0, 0] = 77` and the view-vs-copy consequence.
- **Fancy indexing**: integer-array indices and boolean masks.
- **Element-wise arithmetic** (`+`, `*`, `**`) and the matrix-product operator `@` / `np.dot`.
- The **broadcasting rules** (the 5-rule statement) — we will apply them here, not re-derive them.

If any of these feel shaky, skim the matching section of Lecture 10 before continuing.

Part 2 adds the operations you actually reach for in research code: file I/O, performance measurement, vectorization of scalar code, broadcasting *applications*, linear algebra (`numpy.linalg`), and axis-aware aggregations.
"""


def make_markdown_cell(body: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": body.splitlines(keepends=True),
    }


def cell_text(cell: dict) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def is_target(cell: dict) -> bool:
    text = cell_text(cell).strip()
    first = text[:200]
    if cell["cell_type"] == "markdown":
        return any(sig in first for sig in DELETE_SIGS)
    if cell["cell_type"] == "code":
        return any(sig in first for sig in DELETE_CODE_FRAGS)
    return False


def find_opener_insertion(nb: dict) -> int:
    """Insert opener right after the 'Part 2 picks up' banner."""
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "markdown":
            continue
        text = cell_text(c)
        if "Part 2 picks up" in text or "picks up where Part 1 left off" in text:
            return i + 1
    # Fallback: after TOC
    for i, c in enumerate(nb["cells"]):
        text = cell_text(c)
        if "toc-nested" in text or "On this page" in text:
            return i + 1
    # Final fallback: after title
    for i, c in enumerate(nb["cells"]):
        text = cell_text(c)
        if text.startswith("# Lecture 11"):
            return i + 1
    return 1


def main() -> None:
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    original_count = len(nb["cells"])

    if any(SENTINEL in cell_text(c) for c in nb["cells"]):
        print(f"L11 already carries sentinel — skipping (idempotent). {original_count} cells.")
        return

    # 1. Delete duplicate cells
    kept = []
    deleted_sigs = []
    for c in nb["cells"]:
        if is_target(c):
            deleted_sigs.append(cell_text(c).strip()[:80].replace("\n", " "))
            continue
        kept.append(c)
    nb["cells"] = kept

    # 2. Insert the opener cell
    opener = make_markdown_cell(OPENER_BODY)
    ins_at = find_opener_insertion(nb)
    nb["cells"].insert(ins_at, opener)

    # 3. Add a header above the remaining broadcasting application (outer product)
    for i, c in enumerate(nb["cells"]):
        text = cell_text(c)
        if "Compute outer product of vectors" in text:
            # add a markdown header right before it if not already there
            prev_text = cell_text(nb["cells"][i-1]) if i > 0 else ""
            if "Broadcasting in action" not in prev_text:
                header_body = """<!-- batch2:bcast-applications-v1 -->
### Broadcasting in action

The 5-rule mechanics live in Lecture 10. Here is the single pattern you will reuse most: using broadcasting plus `None` (or `np.newaxis`) to compute an outer product without writing a loop.
"""
                nb["cells"].insert(i, make_markdown_cell(header_body))
            break

    NB_PATH.write_text(
        json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    final_count = len(nb["cells"])
    print(f"L11 dedupe: {original_count} → {final_count} cells "
          f"({len(deleted_sigs)} deleted, {len(nb['cells']) - original_count + len(deleted_sigs)} added)")
    print("\ndeleted signatures:")
    for s in deleted_sigs:
        print(f"  - {s}")


if __name__ == "__main__":
    main()

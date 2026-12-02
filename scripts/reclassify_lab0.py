"""One-shot: reclassify lab-0 code cells whose content is actually markdown.

`supplements/lab-0.ipynb` is a markdown cheat-sheet notebook; several cells
contain literal markdown samples (headings, emphasis, image/LaTeX syntax)
that are mis-labelled as code and crash on execution. We flip them to
markdown.

Cell 34 is `np.` — a stub originally meant to demonstrate IPython tab-
completion. Converted to a markdown cell with a note. The other 6 cells
are pure markdown samples.

Idempotent — safe to re-run.
"""
import json
import pathlib

PATH = pathlib.Path(__file__).resolve().parent.parent / "supplements" / "lab-0.ipynb"

TARGETS = {
    34: (
        "To get tab-completion in Jupyter / IPython, type `np.` then press "
        "**Tab**. A list of available attributes (functions, submodules) "
        "appears.\n"
    ),
    41: None,   # content is already markdown, just reclassify
    44: None,
    112: None,
    114: None,
    116: None,
    118: None,
}


def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    changed = 0
    for idx, replacement in TARGETS.items():
        if idx >= len(data["cells"]):
            continue
        cell = data["cells"][idx]
        if cell["cell_type"] == "markdown" and replacement is None:
            continue
        if replacement is not None:
            cell["source"] = replacement.splitlines(keepends=True)
        cell["cell_type"] = "markdown"
        # strip code-cell-only fields
        cell.pop("execution_count", None)
        cell.pop("outputs", None)
        changed += 1
        print(f"reclassified cell[{idx}] -> markdown")
    if changed:
        PATH.write_text(
            json.dumps(data, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    print(f"done — {changed} cells reclassified")


if __name__ == "__main__":
    main()

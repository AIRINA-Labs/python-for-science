"""Tag notebook cells for nbconvert execution behaviour.

- Cells using built-in `input()` get the `skip-execution` tag. Headless nbconvert
  cannot answer prompts; the cell would hang indefinitely or raise
  StdinNotImplementedError. Students running the notebook interactively still
  see the cell execute.
- Cells that intentionally raise are listed explicitly and get the
  `raises-exception` tag. nbconvert will accept the raise and keep rendering.

Idempotent — safe to re-run.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# cells that intentionally raise, keyed by (relative path, cell index)
INTENTIONAL_RAISES = [
    # 02-variables: shows a SyntaxError from assigning to a literal
    ("lectures/02-variables.ipynb", "128 = a"),
    # 09-errors-debugging: the whole lecture is about exceptions; the first
    # worked example is 2/0
    ("lectures/09-errors-debugging.ipynb", "2/0"),
    ("lectures/09-errors-debugging.ipynb", "2 / 0"),
    # 11-numpy-2: Heaviside scalar function on an array raises intentionally
    # as part of the pedagogy on vectorization. The cell that raises is just
    # `Theta(v1)` where v1 is a numpy array — detect by `Theta(v1)`.
    ("lectures/11-numpy-2.ipynb", "Theta(v1)"),
]

INPUT_RE = re.compile(r"(?<!def\s)(?<!\.)\binput\s*\(")


def cell_text(cell) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def add_tag(cell, tag: str) -> bool:
    meta = cell.setdefault("metadata", {})
    tags = meta.get("tags", []) or []
    if tag in tags:
        return False
    tags.append(tag)
    meta["tags"] = tags
    return True


def mark_intentional(data, path_name: str) -> int:
    marks = [m for p, m in INTENTIONAL_RAISES if p.endswith(path_name)]
    count = 0
    for cell in data["cells"]:
        if cell["cell_type"] != "code":
            continue
        text = cell_text(cell)
        for mark in marks:
            if mark in text:
                if add_tag(cell, "raises-exception"):
                    count += 1
                    break
    return count


def mark_input(data) -> int:
    count = 0
    for cell in data["cells"]:
        if cell["cell_type"] != "code":
            continue
        text = cell_text(cell)
        if INPUT_RE.search(text):
            if add_tag(cell, "skip-execution"):
                count += 1
    return count


def main() -> None:
    files = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        data = json.loads(p.read_text(encoding="utf-8"))
        intentional = mark_intentional(data, p.name)
        inputs = mark_input(data)
        if intentional + inputs > 0:
            p.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            files += 1
            msg = []
            if intentional:
                msg.append(f"{intentional} raises-exception")
            if inputs:
                msg.append(f"{inputs} skip-execution")
            print(f"tagged {p.relative_to(ROOT)}: {', '.join(msg)}")
    print(f"done — {files} notebooks updated")


if __name__ == "__main__":
    main()

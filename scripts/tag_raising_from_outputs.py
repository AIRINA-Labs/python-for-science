"""Tag any code cell that already has an `error` output as `raises-exception`.

Teaching notebooks store expected error outputs (`output_type == 'error'`) from
a prior interactive run. These cells intentionally raise — they demonstrate
exceptions, syntax errors, scope rules, etc. nbconvert needs the tag to let
them raise without failing the whole notebook.

Runs once per content-review session. Idempotent.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def tag(cell) -> bool:
    meta = cell.setdefault("metadata", {})
    tags = meta.get("tags", []) or []
    if "raises-exception" in tags or "skip-execution" in tags:
        return False
    tags.append("raises-exception")
    meta["tags"] = tags
    return True


def process(nb_path: pathlib.Path) -> int:
    data = json.loads(nb_path.read_text(encoding="utf-8"))
    tagged = 0
    for cell in data["cells"]:
        if cell["cell_type"] != "code":
            continue
        for output in cell.get("outputs", []):
            if output.get("output_type") == "error":
                if tag(cell):
                    tagged += 1
                break
    if tagged:
        nb_path.write_text(
            json.dumps(data, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return tagged


def main() -> None:
    total = 0
    for nb in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        n = process(nb)
        if n:
            print(f"tagged {nb.relative_to(ROOT)}: {n} cells")
            total += n
    print(f"done — {total} cells tagged raises-exception from stored error outputs")


if __name__ == "__main__":
    main()

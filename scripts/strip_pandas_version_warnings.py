"""Strip the pandas 'requires version X of numexpr/bottleneck' warnings from
stored notebook outputs.

These were captured during local execution against an Anaconda install that
has slightly older numexpr/bottleneck than what pandas 2.x prefers. CI uses
pinned versions (requirements.txt) and never fires them. They are purely
noise in the deployed outputs.

Idempotent.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

STRIP_RE = re.compile(
    r"^.*UserWarning:\s*Pandas requires version[^\n]*\n[^\n]*from pandas\.core[^\n]*\n",
    re.MULTILINE,
)


def clean_text(text: str) -> tuple[str, int]:
    new, n = STRIP_RE.subn("", text)
    return new, n


def process(nb_path: pathlib.Path) -> int:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    changed = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        new_outputs = []
        for out in cell.get("outputs", []):
            if out.get("output_type") == "stream" and out.get("name") == "stderr":
                raw = out.get("text", [])
                text = "".join(raw) if isinstance(raw, list) else raw
                new, n = clean_text(text)
                if n:
                    changed += n
                    if new.strip():
                        out["text"] = new.splitlines(keepends=True)
                        new_outputs.append(out)
                    # else: drop entirely
                    continue
            new_outputs.append(out)
        cell["outputs"] = new_outputs
    if changed:
        nb_path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def main() -> None:
    total = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        n = process(p)
        if n:
            print(f"{p.relative_to(ROOT)}: {n} warning line(s) stripped")
            total += n
    print(f"done — {total} warnings stripped")


if __name__ == "__main__":
    main()

"""Flatten every notebook to a plain-text file for hand review.

Each cell is prefixed with `[N md]` / `[N code]`. Produces
`CONTENT_AUDIT_DUMPS/<name>.txt` files that the reviewer reads top-to-bottom.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "CONTENT_AUDIT_DUMPS"
OUT.mkdir(exist_ok=True)


def dump(nb_path: pathlib.Path) -> None:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    rel = str(nb_path.relative_to(ROOT)).replace("\\", "/")
    lines = [f"// {rel}\n// {len(nb['cells'])} cells\n"]
    for i, c in enumerate(nb["cells"]):
        src = c.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        tag = c["cell_type"][:4]
        lines.append(f"\n----- [{i:3d} {tag}] -----")
        lines.append(text.rstrip("\n"))
    out_name = nb_path.stem + ".txt"
    (OUT / out_name).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    notebooks = sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    )
    for p in notebooks:
        dump(p)
    print(f"wrote {len(notebooks)} dumps to {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()

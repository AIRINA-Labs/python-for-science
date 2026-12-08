"""Passe Quarto polish 1 — convertir les callouts ad-hoc HTML en callouts Quarto natifs.

Scope strict : les 7 instances de <div><strong>💡 Note:</strong>... et
<div><strong>🔬 In scientific computing:</strong>... en L16/L17. Les
banners banner-* du design system fancy sont intentionnellement
preserves (c'est le langage visuel du site, 14 types documentes).

Transforms :
  <div><strong>💡 Note:</strong> <span>BODY</span></div>
  -> :::{.callout-note}
     BODY
     :::

  <div><strong>🔬 In scientific computing:</strong> <span>BODY</span></div>
  -> :::{.callout-tip title="In scientific computing"}
     BODY
     :::

Idempotent via sentinel `passe-quarto-callouts-v1`.
"""
from __future__ import annotations
import nbformat
import re
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-quarto-callouts-v1"
ROOT = Path(__file__).resolve().parent.parent

NOTE_RE = re.compile(
    r'<div><strong>\s*\U0001F4A1\s*Note:\s*</strong>\s*<span>(.*?)</span></div>',
    re.DOTALL,
)
SCI_RE = re.compile(
    r'<div><strong>\s*\U0001F52C\s*In scientific computing:\s*</strong>\s*<span>(.*?)</span></div>',
    re.DOTALL,
)


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


def convert_callouts(src: str) -> tuple[str, int]:
    count = 0

    def _note_sub(m):
        nonlocal count
        count += 1
        body = m.group(1).strip()
        return f":::{{.callout-note}}\n{body}\n:::"

    def _sci_sub(m):
        nonlocal count
        count += 1
        body = m.group(1).strip()
        return f':::{{.callout-tip title="In scientific computing"}}\n{body}\n:::'

    src = NOTE_RE.sub(_note_sub, src)
    src = SCI_RE.sub(_sci_sub, src)
    return src, count


def process(nb_path: Path) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return f"{nb_path.name}: unchanged"
    total = 0
    cells_touched = 0
    for c in nb.cells:
        if c["cell_type"] != "markdown":
            continue
        src = cell_src(c)
        new, count = convert_callouts(src)
        if count > 0:
            c["source"] = new
            cells_touched += 1
            total += count
    if total > 0:
        mark_sentinel(nb)
        nbformat.write(nb, nb_path)
    return f"{nb_path.name}: {total} callout(s) converted on {cells_touched} cell(s)"


def main() -> int:
    for p in [
        ROOT / "lectures" / "16-decorators.ipynb",
        ROOT / "lectures" / "17-data-apis.ipynb",
    ]:
        print(process(p))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

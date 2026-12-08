"""Passe 3.6ter — purge emoji etendue a tous les notebooks avec la whitelist
semantique etablie en Passe 3.6bis.

Meme regle que Passe 3.6bis (whitelist : 💡 ⚠️ 🔬 ✅ ❗ ❌). Applique
a lectures/01-17 et supplements/*, en skippant L00 deja traite.

Idempotent via sentinel `passe-3-6ter-v1`.
"""
from __future__ import annotations
import nbformat
import re
import sys
import io
import glob
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-6ter-v1"
ROOT = Path(__file__).resolve().parent.parent

KEEP_EMOJIS = {
    "\U0001F4A1",  # 💡
    "⚠",           # ⚠
    "\U0001F52C",  # 🔬
    "✅",
    "❗",
    "❌",
}

EMOJI_RANGES = [
    (0x1F300, 0x1FAFF),
    (0x2600, 0x27BF),
    (0x1F000, 0x1F9FF),
]


def is_emoji(ch: str) -> bool:
    if not ch:
        return False
    cp = ord(ch[0])
    return any(lo <= cp <= hi for lo, hi in EMOJI_RANGES)


def strip_decorative_emojis(text: str) -> tuple[str, int]:
    out_chars = []
    removed = 0
    i = 0
    while i < len(text):
        ch = text[i]
        if is_emoji(ch):
            base = ch
            j = i + 1
            while j < len(text) and text[j] in ("️",):
                j += 1
            if base in KEEP_EMOJIS:
                out_chars.append(text[i:j])
            else:
                removed += 1
            i = j
        else:
            out_chars.append(ch)
            i += 1
    return "".join(out_chars), removed


def process(nb_path: Path) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    if SENTINEL in nb.metadata.get("pypro_passes", []):
        return f"{nb_path.name}: unchanged"
    total_removed = 0
    cells_touched = 0
    for c in nb.cells:
        if c["cell_type"] not in ("markdown", "raw"):
            continue
        src = c.get("source", "")
        if isinstance(src, list):
            src = "".join(src)
        new_src, removed = strip_decorative_emojis(src)
        if removed > 0:
            new_src = re.sub(r" {2,}", " ", new_src)
            new_src = re.sub(r"(<h[1-6][^>]*>)\s+", r"\1", new_src)
            new_src = re.sub(r">\s+(<b>)", r"> \1", new_src)
            c["source"] = new_src
            cells_touched += 1
            total_removed += removed
    if total_removed:
        passes = list(nb.metadata.get("pypro_passes", []))
        if SENTINEL not in passes:
            passes.append(SENTINEL)
        nb.metadata["pypro_passes"] = passes
        nbformat.write(nb, nb_path)
    return f"{nb_path.name}: {cells_touched} cells touched, {total_removed} emojis removed"


def main() -> int:
    paths = []
    for patt in ["lectures/*.ipynb", "supplements/*.ipynb"]:
        for p in sorted(glob.glob(str(ROOT / patt))):
            name = Path(p).name
            if name == "00-shell.ipynb":
                continue  # already processed by Passe 3.6bis
            paths.append(Path(p))
    grand = 0
    for p in paths:
        msg = process(p)
        print(f"  {msg}")
        if "removed" in msg:
            n = int(msg.split("removed")[0].strip().split(", ")[-1].split(" ")[0])
            grand += n
    print(f"\nTotal decorative emojis removed across suite: {grand}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

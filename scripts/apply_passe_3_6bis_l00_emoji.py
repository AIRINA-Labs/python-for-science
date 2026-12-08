"""Passe 3.6bis — reduire la densite emoji en L00.

Regle : whitelist semantique. Les emojis qui signalent une categorie
(Note/Tip/Warning, In scientific computing, OK/critical) restent. Tout
le reste — decoration en heading, decoration de bullet points, puces
decoratives — est retire.

Whitelist (restent) :
  💡 (Tip, Note, Info)
  ⚠️ (Warning)
  🔬 (In scientific computing)
  ✅ (Done, Validated)
  ❗ (Critical)

Stripped (retires) :
  🧾 🔩 🚀 🧪 🗺️ 🔹 🎯 🏆 🔥 ⭐ 📌 📝 🎉 🎓 📚 🐍 🧠 ✨ 🔧 🛠️ 💻 📊 ...
  et tout autre emoji hors whitelist.

Idempotent via sentinel `passe-3-6bis-v1`.
"""
from __future__ import annotations
import nbformat
import re
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-6bis-v1"
ROOT = Path(__file__).resolve().parent.parent

# Whitelist of emojis to KEEP (semantic signalling in callouts)
KEEP_EMOJIS = {
    "\U0001F4A1",  # 💡 Light bulb — Tip / Note
    "⚠",      # ⚠ Warning
    "\U0001F52C",  # 🔬 Microscope — In scientific computing
    "✅",      # ✅ Check mark button — Done / Validated
    "❗",      # ❗ Exclamation
    "❌",      # ❌ Cross mark — error indicator
}

# All emoji ranges we care about stripping
EMOJI_RANGES = [
    (0x1F300, 0x1FAFF),  # Misc symbols + emoji supplement + extended-A
    (0x2600, 0x27BF),    # Misc symbols + dingbats (arrows, warning)
    (0x1F000, 0x1F9FF),  # Misc symbols/pictographs, Enclosed alphanumeric supplement
]


def is_emoji(ch: str) -> bool:
    if not ch:
        return False
    cp = ord(ch[0])
    return any(lo <= cp <= hi for lo, hi in EMOJI_RANGES)


def strip_decorative_emojis(text: str) -> tuple[str, int]:
    """Return (cleaned_text, count_removed)."""
    out_chars = []
    removed = 0
    i = 0
    while i < len(text):
        ch = text[i]
        if is_emoji(ch):
            # Match this emoji + optional variation selector + ZWJ sequences
            # For simplicity, keep only the base emoji in whitelist check.
            base = ch
            # Skip variation selector (U+FE0F) that often follows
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


def main() -> int:
    nb_path = ROOT / "lectures" / "00-shell.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if SENTINEL in nb.metadata.get("pypro_passes", []):
        print("L00: emoji audit already applied — unchanged")
        return 0

    total_removed = 0
    cells_touched = 0
    for i, c in enumerate(nb.cells):
        src = c.get("source", "")
        if isinstance(src, list):
            src = "".join(src)
        new_src, removed = strip_decorative_emojis(src)
        if removed > 0:
            # Also collapse any double spaces that emoji removal may have created
            new_src = re.sub(r" {2,}", " ", new_src)
            # Clean up heading tags like "<h2>  Text" -> "<h2>Text"
            new_src = re.sub(r"(<h[1-6][^>]*>)\s+", r"\1", new_src)
            # Banner headings: "> <b>Label</b>" cleanup (space after >)
            new_src = re.sub(r">\s+(<b>)", r"> \1", new_src)
            c["source"] = new_src
            cells_touched += 1
            total_removed += removed

    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes
    nbformat.write(nb, nb_path)

    print(f"L00: {cells_touched} cells touched, {total_removed} decorative emojis removed")
    print(f"     whitelist kept intact: {sorted(KEEP_EMOJIS)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

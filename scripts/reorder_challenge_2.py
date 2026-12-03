"""Reorder challenge-2 question blocks by L1/L2/L3 level.

The agent audit flagged: Q23, Q24, Q25 are tagged L1 but sit at the end
after the L3 block. Re-emit all 25 questions grouped by level so the
difficulty ramps monotonically from easy to hard.

Idempotent via marker.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

MARKER = "challenge2-reordered-by-level-v1"

Q_RE = re.compile(
    r"(####\s+Question\s+\d+\s*(?:\n+\s*)?\*\*Level\s+(\d)\*\*.*?)(?=####\s+Question\s+\d+|\Z)",
    re.DOTALL,
)


def main() -> None:
    p = ROOT / "supplements/challenge-2.ipynb"
    nb = json.loads(p.read_text(encoding="utf-8"))
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        if MARKER in text or "Question 1" not in text:
            continue
        matches = Q_RE.findall(text)
        if len(matches) < 20:
            print(f"skip: expected 20+ question blocks, got {len(matches)}")
            return
        # keep original order within each level (stable sort by level)
        blocks = []
        for m in Q_RE.finditer(text):
            blocks.append((int(m.group(2)), m.start(), m.group(0).rstrip()))
        blocks.sort(key=lambda t: (t[0], t[1]))
        # pre-question header is everything before the first question
        first_start = Q_RE.search(text).start()
        pre = text[:first_start]
        # renumber questions 1..N preserving the inner structure
        rebuilt_blocks = []
        for new_num, (_, _, block) in enumerate(blocks, start=1):
            renumbered = re.sub(
                r"####\s+Question\s+\d+",
                f"#### Question {new_num}",
                block,
                count=1,
            )
            rebuilt_blocks.append(renumbered)
        new_text = f"<!-- {MARKER} -->\n{pre}" + "\n\n---\n\n".join(rebuilt_blocks) + "\n"
        cell["source"] = new_text.splitlines(keepends=True)
        p.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        counts = {1: 0, 2: 0, 3: 0}
        for lvl, _, _ in blocks:
            counts[lvl] = counts.get(lvl, 0) + 1
        print(
            f"done — reordered {len(blocks)} questions "
            f"(L1={counts[1]}, L2={counts[2]}, L3={counts[3]})"
        )
        return
    print("no suitable cell found")


if __name__ == "__main__":
    main()

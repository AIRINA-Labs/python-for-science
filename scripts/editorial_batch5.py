"""Editorial batch 5 — re-tier C1 and C2.

Agent 3 audit findings:
  C1 mis-tier: problems 24, 25, 42, 43, 44 are intermediate-to-advanced
    but sit in a 'beginner' file with no label.
  C2 mis-tier: Q1-Q8 are actually beginner (factorial, square, divisible-
    by-7) but sit in an 'intermediate' file. Q23 is a 5-line generator
    that should be star-rated at ★ not ★★.

Rather than physically moving problems between files (which breaks
cross-references and renumbers), we:

  * Add a top-of-file difficulty-tier legend + a 'calibration note'
    listing exactly which problems are mis-tiered and where they truly
    belong.
  * Insert inline ★ / ★★ / ★★★ markers immediately after each problem
    number so students know the true tier at a glance.

Tier-marker policy:
  ★    = genuinely matches the file's declared level
  ★★   = sits one tier above the file's level
  ★★★  = sits two tiers above

Idempotent via <!-- batch5:*-v1 --> sentinels.
"""

from __future__ import annotations
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
C1_PATH = ROOT / "supplements" / "challenge-1.ipynb"
C2_PATH = ROOT / "supplements" / "challenge-2.ipynb"
C1_SENTINEL = "batch5:c1-tiers-v1"
C2_SENTINEL = "batch5:c2-tiers-v1"

# ----- Per-problem tier tags -----
# C1 declared tier: beginner (★). Flag mis-tiered items.
C1_TIERS: dict[int, str] = {
    # mis-tiered — intermediate:
    24: "★★",    # third-person morphology
    25: "★★",    # -ing form heuristics
    42: "★★",    # sentence splitter
    43: "★★",    # largest anagram group
    # mis-tiered — advanced:
    44: "★★★",   # balanced-brackets generator + verifier
    45: "★★",    # word chain game
    # everything else gets ★ by default
}

# C2 declared tier: intermediate (★★). Flag mis-tiered items.
C2_TIERS: dict[int, str] = {
    1: "★",  2: "★",  3: "★",  4: "★",  5: "★",  6: "★",  7: "★",  8: "★",   # beginner
    23: "★",                                                                   # 5-liner
    # everything else gets ★★ by default
}

# ----- Tier legend prose -----
C1_LEGEND = f"""<!-- {C1_SENTINEL} -->
<div class="banner banner-objective">
<p class="banner-heading">📐 Difficulty-tier legend</p>

Each problem below is tagged with a ★ marker indicating its **actual** difficulty, independent of the file it lives in.

- **★** — beginner: single concept in isolation, matches this file's declared level.
- **★★** — intermediate: an extra wrinkle (recursion, text heuristics, non-trivial state).
- **★★★** — advanced: multi-step algorithm or protocol design.

**Calibration note.** The following problems are mis-tiered for a *beginner* file and would fit Challenge 2 or 3 better:

- Problems **24, 25** (English morphology heuristics — third-person, `-ing` form) → intermediate text processing, C2 material.
- Problems **42, 43** (sentence splitter, largest anagram group) → intermediate.
- Problem **44** (balanced-brackets generator + verifier) → advanced; the generator half is a Catalan-number recursion.
- Problem **45** (word chain game) → intermediate.

Treat items marked ★★ or ★★★ as stretch problems if you are following the beginner track.

</div>
"""

C2_LEGEND = f"""<!-- {C2_SENTINEL} -->
<div class="banner banner-objective">
<p class="banner-heading">📐 Difficulty-tier legend</p>

Each problem below is tagged with a ★ marker indicating its **actual** difficulty, independent of the file it lives in.

- **★** — beginner: single concept in isolation, C1 register.
- **★★** — intermediate: matches this file's declared level.
- **★★★** — advanced: multi-step design, C3 register.

**Calibration note.** The following questions are mis-tiered for an *intermediate* file and would fit Challenge 1 better:

- **Q1–Q8** (factorial, square function, divisible-by-7, basic arithmetic predicates) — these are beginner-tier warmups and would sit comfortably in C1.
- **Q23** (one-line generator inside a class) — ★ difficulty despite being nominally L3.

If you are moving up from C1, you can either skip Q1–Q8 (you have seen the pattern) or use them as a timing baseline before attempting Q9 onward.

</div>
"""


def tier_c1(n: int) -> str:
    return C1_TIERS.get(n, "★")


def tier_c2(n: int) -> str:
    return C2_TIERS.get(n, "★★")


def inject_markers_c1(body: str) -> str:
    """Add ★ marker after each 'N. <Capitalized word>' pattern in C1.

    C1 problems look like: `1. Create a function \`find_max()\` ...` — no
    bold wrapper. Match any line that starts with digits + `. ` + a
    capital letter (skipping already-tagged lines)."""
    def repl(m: re.Match) -> str:
        num = int(m.group(1))
        rest = m.group(2)
        return f"{num}. {tier_c1(num)} {rest}"

    return re.sub(
        r"^(\d{1,2})\.\s+((?!★)[A-Z\*`][\S ]+)",
        repl,
        body,
        flags=re.MULTILINE,
    )


def inject_markers_c2(body: str) -> str:
    """Add ★ marker after each '#### Question N' heading in C2."""
    def repl(m: re.Match) -> str:
        num = int(m.group(1))
        return f"#### Question {num} {tier_c2(num)}"

    return re.sub(
        r"^####\s+Question\s+(\d{1,2})(?!\s*★)",  # don't double-tag
        repl,
        body,
        flags=re.MULTILINE,
    )


def process(nb_path: pathlib.Path, sentinel: str, legend: str, injector) -> bool:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    changed = False
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        if sentinel in src:
            return False
        if "# PyPro: Challenge" in src or "# PyPro" in src or "#### Question 1" in src:
            new = legend + "\n" + injector(src)
            cell["source"] = new.splitlines(keepends=True)
            changed = True
            break
    if changed:
        nb_path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return changed


def main() -> None:
    c1_ok = process(C1_PATH, C1_SENTINEL, C1_LEGEND, inject_markers_c1)
    c2_ok = process(C2_PATH, C2_SENTINEL, C2_LEGEND, inject_markers_c2)
    print(f"C1: {'tagged' if c1_ok else 'already done'}")
    print(f"C2: {'tagged' if c2_ok else 'already done'}")


if __name__ == "__main__":
    main()

"""Remove heavy UI chrome from notebooks: instructor banners, in-cell TOC, etc.

The user flagged:
  - The 20-line instructor/affiliation/email/LinkedIn/progress-dots header at the
    top of every lecture — remove entirely.
  - The in-cell Table of Contents — Quarto auto-generates a right-side TOC;
    the hand-rolled one is redundant and visually heavy.
  - Learning Objectives and Key Takeaways — keep the content, drop the banner
    chrome (and the emoji-heavy heading). Use a lean "What you'll learn" /
    "Key takeaways" markdown subhead.

Also removes:
  - banner-index-link (Course Index chip at top — Quarto sidebar replaces it)
  - banner-end (end-of-lecture celebration — redundant with prev/next nav)
  - banner-back-to-toc inline links scattered through notebooks (they pointed
    at the now-removed TOC)

Idempotent — safe to re-run.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# cells whose entire content matches these classes get deleted
DELETE_IF_CLASS = {
    "banner-course-header",
    "banner-toc",
    "banner-index-link",
    "banner-end",
}

# banner-back-to-toc appears inline inside other cells; strip the block
BACK_TO_TOC_BLOCK = re.compile(
    r'<div class="banner-back-to-toc"[^>]*>.*?</div>',
    re.DOTALL | re.IGNORECASE,
)

# dangling TOC anchor <a id="table-of-contents">…
TOC_ANCHOR_RE = re.compile(
    r'<a[^>]+id="table-of-contents"[^>]*></a>\s*',
    re.IGNORECASE,
)


# banner-objective: unwrap and relabel
BANNER_OBJECTIVE_RE = re.compile(
    r'<div\s+class="banner\s+banner-objective"[^>]*>(.*?)</div>',
    re.DOTALL | re.IGNORECASE,
)
# banner-takeaway: same treatment
BANNER_TAKEAWAY_RE = re.compile(
    r'<div\s+class="banner\s+banner-takeaway"[^>]*>(.*?)</div>',
    re.DOTALL | re.IGNORECASE,
)
# inner <h3>...</h3> replaced with lean label
LEARN_H3_RE = re.compile(
    r"<h3[^>]*>\s*🎯\s*(?:<b>\s*)?Learning\s+Objectives\s*(?:</b>\s*)?</h3>",
    re.IGNORECASE,
)
TAKE_H3_RE = re.compile(
    r"<h3[^>]*>\s*🎯\s*(?:<b>\s*)?Key\s+Takeaways\s*(?:</b>\s*)?</h3>",
    re.IGNORECASE,
)


def rewrite_objective(match: re.Match) -> str:
    inner = match.group(1)
    inner = LEARN_H3_RE.sub('<h3 class="learn-heading">What you’ll learn</h3>', inner)
    return f'<div class="learn-block">{inner}</div>'


def rewrite_takeaway(match: re.Match) -> str:
    inner = match.group(1)
    inner = TAKE_H3_RE.sub('<h3 class="learn-heading">Key takeaways</h3>', inner)
    return f'<div class="learn-block">{inner}</div>'


def cell_starts_with_banner(cell, class_name: str) -> bool:
    """True if the cell's first content block (after anchors) is a div with this class.

    Reliable even when the banner has deeply-nested inner divs that would break
    a naive <div...>...</div> regex. We just look at the opening tag.
    """
    if cell["cell_type"] != "markdown":
        return False
    src = cell.get("source", [])
    text = ("".join(src) if isinstance(src, list) else src).strip()
    stripped = re.sub(r"^(?:<a[^>]*></a>\s*)+", "", text)
    m = re.match(r'<div\s+class="([^"]+)"', stripped)
    if not m:
        return False
    return class_name in m.group(1).split()


def sanitize_text(text: str) -> str:
    text = BACK_TO_TOC_BLOCK.sub("", text)
    text = TOC_ANCHOR_RE.sub("", text)
    text = BANNER_OBJECTIVE_RE.sub(rewrite_objective, text)
    text = BANNER_TAKEAWAY_RE.sub(rewrite_takeaway, text)
    return text


def process_notebook(path: pathlib.Path) -> bool:
    data = json.loads(path.read_text(encoding="utf-8"))
    new_cells = []
    changed = False
    for cell in data["cells"]:
        # drop if it opens with a banner we hate
        drop = False
        for cls in DELETE_IF_CLASS:
            if cell_starts_with_banner(cell, cls):
                drop = True
                break
        if drop:
            changed = True
            continue
        if cell["cell_type"] == "markdown":
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            new = sanitize_text(text)
            if new != text:
                if new.strip() == "":
                    # cell became empty after cleanup
                    changed = True
                    continue
                cell["source"] = new.splitlines(keepends=True)
                changed = True
        new_cells.append(cell)
    if changed:
        data["cells"] = new_cells
        path.write_text(
            json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def main() -> None:
    files = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        if process_notebook(p):
            files += 1
            print(f"trimmed {p.relative_to(ROOT)}")
    print(f"done — {files} notebooks trimmed")


if __name__ == "__main__":
    main()

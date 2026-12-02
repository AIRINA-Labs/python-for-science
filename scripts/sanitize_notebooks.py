"""Strip inline color styles from notebook markdown cells and add semantic classes.

Problem: notebooks ship with ~1,350 inline-style HTML banners using hard-coded
light-mode colors (e.g. `background: linear-gradient(135deg, #e8f5e9, #f1f8e9)`).
In dark mode the banners either remain light and clash with the dark page, or
their dark inner text becomes unreadable against the (now disabled) light bg.

Fix:
  1. Strip every `style="..."` and `style='...'` attribute from HTML inside
     markdown cells. The structural `<div>` / `<h3>` / `<p>` scaffolding
     remains, but renders with theme-aware default styling.
  2. For recognizable banner types (Learning Objectives, Summary, etc.), add a
     semantic class so styles.css can style them consistently in both themes.
  3. Strip obsolete '"due on <date>" lines in the challenge notebooks.
  4. Normalize whitespace left behind by the cleanup.

Idempotent — re-running on a cleaned notebook is a no-op.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# ---------- banner recognition ----------
BANNER_PATTERNS = [
    (r"🎯\s*(?:<b>\s*)?Learning\s+Objectives",       "banner banner-objective"),
    (r"🎯\s*(?:<b>\s*)?Key\s+Takeaways",             "banner banner-takeaway"),
    (r"📑\s*(?:<b>\s*)?Table\s+of\s+Contents",       "banner banner-toc"),
    (r"🔗\s*(?:<b>\s*)?Resources",                   "banner banner-resources"),
    (r"🔗\s*(?:<b>\s*)?Building\s+on\s+What",        "banner banner-bridge"),
    (r"🔗\s*(?:<b>\s*)?Key\s+Concepts",              "banner banner-concepts"),
    (r"🔩\s*(?:<b>\s*)?Key\s+Concepts",              "banner banner-concepts"),
    (r"🧾\s*(?:<b>\s*)?Summary",                     "banner banner-summary"),
    (r"🌍\s*(?:<b>\s*)?Real-World",                  "banner banner-real"),
    (r"📝\s*(?:<b>\s*)?Practice\s+Exercises",        "banner banner-practice"),
    (r"🧠\s*(?:<b>\s*)?Exercise",                    "banner banner-exercise"),
    (r"⚠️\s*<b>Archived\s+site",                     "banner banner-archive"),
    (r"🏁\s*End\s+of\s+Lecture",                     "banner banner-end"),
    (r"📚\s*Course\s+Index",                         "banner-index-link"),
    (r"PyPro-SCiDaS",                                "banner banner-course-header"),
    (r"↑\s*Back\s+to\s+TOC",                         "banner-back-to-toc"),
    (r"🔧\s*(?:<b>\s*)?How\s+to\s+Run",              "banner banner-howto"),
    (r"⚙\s*️?\s*Types\s+of\s+Shells",                 "banner banner-detail"),
]

STYLE_RE = re.compile(r"""\s*(style|bgcolor|color|align)\s*=\s*(?:"[^"]*"|'[^']*')""", re.IGNORECASE)
INLINE_ATTR_RE = re.compile(r"""\s+(width|height|border|cellpadding|cellspacing|valign)\s*=\s*(?:"[^"]*"|'[^']*'|\d+)""", re.IGNORECASE)
CLASS_RE = re.compile(r"""\sclass\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)

DIV_OPEN_RE = re.compile(r"<div\b([^>]*)>", re.IGNORECASE | re.DOTALL)


def strip_inline_styles(text: str) -> str:
    """Remove every style=... bgcolor=... color=... attribute from HTML."""
    out = STYLE_RE.sub("", text)
    out = INLINE_ATTR_RE.sub("", out)
    # tidy multiple spaces inside tags
    out = re.sub(r"<(\w+)(\s+[^>]*?)?\s+>", r"<\1\2>", out)
    out = re.sub(r"  +(/?>)", r" \1", out)
    return out


def attach_class_to_outermost_div(text: str, class_name: str) -> str:
    """Add class_name to the first <div> in the cell."""
    def replace_first(match):
        existing = match.group(1)
        cls_m = CLASS_RE.search(existing)
        if cls_m:
            existing_cls = cls_m.group(1) or cls_m.group(2) or ""
            if class_name in existing_cls.split():
                return match.group(0)
            new_cls = f"{existing_cls} {class_name}".strip()
            new_existing = CLASS_RE.sub(f' class="{new_cls}"', existing, count=1)
            return f"<div{new_existing}>"
        return f'<div class="{class_name}"{existing}>'
    return DIV_OPEN_RE.sub(replace_first, text, count=1)


def classify_cell(text: str) -> str | None:
    for pattern, cls in BANNER_PATTERNS:
        if re.search(pattern, text):
            return cls
    return None


# patterns in challenge-1/2/3: "### This challenge is due on ... at 8pm."
DUE_LINE_RE = re.compile(
    r"^\s*(?:###+\s+)?This\s+challenge\s+is\s+due\s+on[^\n]*\n?",
    re.IGNORECASE | re.MULTILINE,
)


def sanitize_cell_source(text: str, path_name: str) -> str:
    original = text
    # remove due-date lines
    text = DUE_LINE_RE.sub("", text)
    # strip inline styles
    text = strip_inline_styles(text)
    # tag the outermost div with a semantic class
    cls = classify_cell(text)
    if cls and "<div" in text:
        text = attach_class_to_outermost_div(text, cls)
    # collapse >3 blank lines
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text


def main() -> None:
    touched_files = 0
    touched_cells = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        data = json.loads(p.read_text(encoding="utf-8"))
        changed = False
        for cell in data["cells"]:
            if cell["cell_type"] != "markdown":
                continue
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            new = sanitize_cell_source(text, p.name)
            if new != text:
                cell["source"] = new.splitlines(keepends=True)
                changed = True
                touched_cells += 1
        if changed:
            p.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            touched_files += 1
            print(f"sanitized {p.relative_to(ROOT)}")
    print(f"done — {touched_cells} markdown cells cleaned across {touched_files} notebooks")


if __name__ == "__main__":
    main()

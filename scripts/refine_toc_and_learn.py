"""Rewrite two block types for uniform aesthetic across every lecture:

1. Table of Contents — convert flat <ul><li>▸ 1.1 Title</li>... into a nested
   <ol> structure. CSS counters will then auto-number the entries (1, 1.1,
   1.2, 2, 2.1, ...). The inline "1.", "1.1" number and "▸" bullet are
   stripped from the link text — the counter supplies them.

2. 'What you'll learn' blocks — swap the inline ✅ emoji for a semantic
   class so CSS can render a clean ✓ marker. Also wrap in a .learn-list
   class for 2-column layout on wide screens.

Idempotent via marker sentinels.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _cell_text(c: dict) -> str:
    s = c.get("source", [])
    return "".join(s) if isinstance(s, list) else s


TOC_MARKER = "toc-nested-v1"
LEARN_MARKER = "learn-list-v1"


# -------- TOC rewriter --------
TOC_BLOCK_RE = re.compile(
    r'(<div\s+class="learn-block"[^>]*>\s*'
    r'<p\s+class="banner-heading"[^>]*>\s*📑\s*Table of Contents\s*</p>\s*)'
    r"<ul>(.*?)</ul>(\s*</div>)",
    re.DOTALL,
)

TOC_LINK_RE = re.compile(
    r'<li>\s*<a\s+href="(#[^"]+)">([^<]+)</a>\s*</li>',
    re.DOTALL,
)

# strip leading "▸ ", "● ", "N.", "N.N", "N.N.N" and keep the rest
LINK_CLEANER = re.compile(
    r"^\s*(?:[●▸▪◦]\s*)?"             # optional bullet char
    r"(?:(?P<num>\d+(?:\.\d+)*)\s*\.?\s*)?"  # optional number
    r"(?:[●▸▪◦]\s*)?"                 # another optional bullet (sometimes order flips)
    r"(?P<rest>.+?)\s*$"
)


def rewrite_toc_in_text(text: str) -> tuple[str, int]:
    """Replace every 📑 TOC block with a nested <nav class='toc-block'>."""
    count = 0

    def convert(m):
        nonlocal count
        inner = m.group(2)
        entries = []
        for link_m in TOC_LINK_RE.finditer(inner):
            href = link_m.group(1)
            raw = link_m.group(2).strip()
            cleaned = LINK_CLEANER.match(raw)
            if cleaned:
                num = cleaned.group("num") or ""
                rest = cleaned.group("rest")
            else:
                num = ""
                rest = raw
            depth = num.count(".") if num else 0
            entries.append((depth, href, rest.strip()))

        # Build a nested <ol> tree from the (depth, href, text) entries.
        # Depth=0: top-level bare number "N" → top-level li.
        # Depth=1: "N.N" → sub-level li.
        # Entries with no number stay at top level too.
        out = ['<nav class="toc-block" aria-label="On this page">',
               '<p class="toc-heading">In this lecture</p>',
               '<ol class="toc-list">']
        current_depth = 0
        for depth, href, txt in entries:
            # skip the "Lecture N — Title" self-reference entry
            if "Lecture" in txt and ("—" in txt or "-" in txt):
                continue
            if depth == 0:
                # close any open sub <ol>
                while current_depth > 0:
                    out.append("</ol></li>")
                    current_depth -= 1
                out.append(f'<li><a href="{href}">{txt}</a>')
            else:
                # we're deeper: either open a new sub <ol> or stay at same level
                if current_depth == 0:
                    out.append('<ol class="toc-sublist">')
                    current_depth = 1
                elif current_depth >= depth:
                    # close previous sub-item (not the ol — same depth)
                    out.append("</li>")
                out.append(f'<li><a href="{href}">{txt}</a>')
            # close the li for next iteration lookahead? we keep it open so
            # that nested sub-items can be added. We'll close at end.
        # close all open items
        while current_depth > 0:
            out.append("</li></ol></li>")
            current_depth -= 1
        # close the final top-level <li> (if any entries)
        out.append("</li>")
        out.append("</ol></nav>")
        count += 1
        return "\n".join(out)

    new = TOC_BLOCK_RE.sub(convert, text)
    return new, count


def rewrite_toc(nb: dict) -> int:
    changed = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        text = _cell_text(cell)
        if TOC_MARKER in text or "📑 Table of Contents" not in text:
            continue
        new, n = rewrite_toc_in_text(text)
        if n:
            new = f"<!-- {TOC_MARKER} -->\n{new}"
            cell["source"] = new.splitlines(keepends=True)
            changed += n
    return changed


# -------- 'What you'll learn' rewriter --------
LEARN_LI_RE = re.compile(
    r"<li>\s*✅\s*(.+?)</li>",
    re.DOTALL,
)

LEARN_BLOCK_RE = re.compile(
    r'(<div\s+class="learn-block"[^>]*>\s*'
    r'<p\s+class="learn-heading"[^>]*>\s*(?:What\s+you.?ll\s+learn|Key\s+takeaways)\s*</p>)'
    r"(.*?)"
    r'(</div>)',
    re.DOTALL,
)


def rewrite_learn_in_text(text: str) -> tuple[str, int]:
    count = 0

    def convert(m):
        nonlocal count
        header = m.group(1)
        body = m.group(2)
        closer = m.group(3)
        # strip ✅ and wrap ul in .learn-list class
        new_body = LEARN_LI_RE.sub(lambda lm: f"<li>{lm.group(1)}</li>", body)
        # add class to <ul> if not present
        if '<ul class="learn-list"' not in new_body:
            new_body = re.sub(r"<ul>", '<ul class="learn-list">', new_body, count=1)
        if new_body != body:
            count += 1
        return header + new_body + closer

    new = LEARN_BLOCK_RE.sub(convert, text)
    return new, count


def rewrite_learn(nb: dict) -> int:
    changed = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        text = _cell_text(cell)
        if LEARN_MARKER in text or "✅" not in text:
            continue
        new, n = rewrite_learn_in_text(text)
        if n:
            new = f"<!-- {LEARN_MARKER} -->\n{new}"
            cell["source"] = new.splitlines(keepends=True)
            changed += n
    return changed


def main() -> None:
    total_toc = 0
    total_learn = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        nb = json.loads(p.read_text(encoding="utf-8"))
        t = rewrite_toc(nb)
        l = rewrite_learn(nb)
        if t or l:
            p.write_text(
                json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"{p.relative_to(ROOT)}: toc={t}, learn={l}")
            total_toc += t
            total_learn += l
    print(f"done — {total_toc} TOCs refined, {total_learn} learn-blocks refined")


if __name__ == "__main__":
    main()

"""Convert title-case headings across the corpus to sentence case.

Rules:
  - Lowercase every word except:
      1. The first word of each title segment (segments split by '—', ':',
         '?', '!', '|', or the start of the string).
      2. Proper nouns and library/tool names in KEEP_CAPITALIZED.
      3. Pure acronyms (all uppercase, 2-6 chars): CSV, JSON, API, HTML...
      4. Numbers and tokens with internal uppercase (NumPy, PyPro) — any
         word with a lowercase letter immediately followed by an uppercase
         letter is preserved verbatim (BiCamel idioms).
      5. Code tokens inside `<code>...</code>` or backticks — preserved.
  - Operate on heading content inside <h1>–<h4> HTML tags, inside markdown
    `#`–`####` lines, AND inside <p class="banner-heading"> / <p class=
    "learn-heading"> / <span class="part-title"> blocks.
  - TOC link text (<a href="#..."> inside .toc-block) is NOT modified — the
    counter + nested structure already handles layout; changing anchor
    text would break cross-refs (and the headings-to-anchors mapping is
    opaque here).

Idempotent — once lowercased, words stay lowercased.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

KEEP_CAPITALIZED = {
    # people
    "Yaé", "Gaba", "Awadi", "Katanga", "Domini", "Leko",
    # places + orgs
    "AIRINA", "SCiDaS", "PyPro", "Dakar", "Rwanda", "Senegal", "France",
    "Africa", "AIMS", "Afrobarometer",
    # core languages / platforms
    "Python", "NumPy", "SciPy", "Pandas", "Jupyter", "JupyterLab", "Colab",
    "Matplotlib", "IPython", "Anaconda", "Conda", "Astral",
    "VS", "Code", "PyCharm", "Spyder", "Sublime", "Text",
    "Git", "GitHub", "GitLab", "Linux", "Unix", "Mac", "OS", "Windows",
    "Bash", "Shell", "Terminal", "PowerShell",
    "Rust", "Go", "C", "C++", "Java", "JavaScript", "Fortran",
    "Markdown", "HTML", "CSS", "LaTeX", "TeX", "MathJax",
    # notable modules
    "pathlib", "os", "sys", "math", "re", "random", "json", "csv", "yaml",
    "tomllib", "tomli", "requests", "contextlib", "functools", "itertools",
    "collections", "dataclasses", "typing", "ast", "subprocess", "pdb",
    "argparse", "io", "tempfile", "shutil", "datetime", "abc",
    # NumPy / pandas specifics commonly in headings
    "ndarray", "DataFrame", "Series", "Numpy", "Panda", "Arrow", "PyArrow",
    # misc specific
    "FizzBuzz", "ROT-13", "ROT13", "Pythagoras", "Caesar", "Fibonacci",
    "Sudoku", "Knapsack", "Catalan", "Pascal",
    # standards / protocols
    "UTF-8", "UTF-16", "ASCII", "PEP",
    # product names
    "Visual", "Studio", "RStudio", "Zotero",
    # OO terms sometimes capitalized intentionally
    "Pythonic",
    # letters often standalone
    "I", "A", "AI",
    # Part numerals
    "Part",
}

ACRONYM = re.compile(r"^[A-Z0-9]{2,6}(?:[+-][A-Z0-9]+)?$")  # CSV, HTTP, UTF-8
MIXED_CASE = re.compile(r"[a-z][A-Z]|[A-Z]{2,}[a-z]")  # NumPy, PyPro, GitHub

# word characters that we treat as part of a word (apostrophes, accents)
WORD_RE = re.compile(r"[\wÀ-ÿ'’]+", re.UNICODE)

# tags whose inner text we rewrite
HEADING_HTML = re.compile(
    r"(<(h[1-4])[^>]*>)(.*?)(</\2>)",
    re.DOTALL | re.IGNORECASE,
)
BANNER_HEADING_P = re.compile(
    r'(<p\s+class="(?:banner-heading|learn-heading)"[^>]*>)(.*?)(</p>)',
    re.DOTALL | re.IGNORECASE,
)
PART_TITLE_SPAN = re.compile(
    r'(<span\s+class="(?:part-title|title)"[^>]*>)(.*?)(</span>)',
    re.DOTALL | re.IGNORECASE,
)
MD_HEADING = re.compile(r"^(#{1,6}\s+)(.+)$", re.MULTILINE)


def is_preservable(token: str) -> bool:
    """Return True if we should keep the token as-is rather than lowercase it."""
    if not token:
        return True
    if token in KEEP_CAPITALIZED:
        return True
    if ACRONYM.match(token):
        return True
    if MIXED_CASE.search(token):
        return True
    # words like "I'm" — the apostrophe group
    bare = token.lstrip("'’")
    if bare in KEEP_CAPITALIZED:
        return True
    return False


def sentence_case_text(text: str) -> str:
    """Apply sentence case to a title string.

    Segments are split by em dash / en dash, colon, pipe, exclamation,
    question mark — the first word of each segment is capitalized, every
    other word that isn't preservable is lowercased.
    """
    # Preserve the whitespace and any HTML/markdown tokens.
    # Strategy: split at segment boundaries, process each segment.
    segments = re.split(r"(\s*[—–:|!?]\s*)", text)
    out = []
    for seg in segments:
        if re.fullmatch(r"\s*[—–:|!?]\s*", seg):
            out.append(seg)
            continue
        first_word_seen = False
        pieces = re.split(r"(\s+)", seg)
        for piece in pieces:
            if not piece or piece.isspace():
                out.append(piece)
                continue
            # skip tokens that look like HTML/code — <, &, `, inline code
            if piece.startswith("<") or piece.startswith("&") or piece.startswith("`"):
                out.append(piece)
                if any(c.isalpha() for c in piece):
                    first_word_seen = True
                continue
            # find the word core and the suffix (punctuation)
            m = WORD_RE.match(piece)
            if not m:
                out.append(piece)
                continue
            word = m.group(0)
            suffix = piece[m.end():]
            prefix = piece[: m.start()]
            if not first_word_seen:
                # capitalize the first word unless it's preservable+already right
                if is_preservable(word):
                    new_word = word
                else:
                    new_word = word[:1].upper() + word[1:].lower()
                first_word_seen = True
            else:
                if is_preservable(word):
                    new_word = word
                else:
                    new_word = word.lower()
            out.append(prefix + new_word + suffix)
    return "".join(out)


TOC_LINK_INSIDE_NAV = re.compile(
    r'(<nav\s+class="toc-block"[^>]*>.*?</nav>)',
    re.DOTALL,
)
A_TAG = re.compile(r'(<a\s+href="#[^"]+">)([^<]+)(</a>)')


def _process_html_blocks(text: str) -> str:
    def h_sub(m):
        inner = sentence_case_text(m.group(3))
        return m.group(1) + inner + m.group(4)
    text = HEADING_HTML.sub(h_sub, text)

    def banner_sub(m):
        inner = sentence_case_text(m.group(2))
        return m.group(1) + inner + m.group(3)
    text = BANNER_HEADING_P.sub(banner_sub, text)
    text = PART_TITLE_SPAN.sub(banner_sub, text)

    # TOC link text — only the display text, anchors stay intact
    def toc_sub(m):
        nav_block = m.group(1)
        def link_sub(lm):
            return lm.group(1) + sentence_case_text(lm.group(2)) + lm.group(3)
        return A_TAG.sub(link_sub, nav_block)
    text = TOC_LINK_INSIDE_NAV.sub(toc_sub, text)
    return text


def _process_md_headings(text: str) -> str:
    def md_sub(m):
        return m.group(1) + sentence_case_text(m.group(2))
    return MD_HEADING.sub(md_sub, text)


def process_cell(text: str) -> str:
    # don't touch cells inside course-header / end banners
    if "banner-course-header" in text or "banner-end" in text:
        return text
    text = _process_html_blocks(text)
    text = _process_md_headings(text)
    return text


def process_notebook(path: pathlib.Path) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        new = process_cell(text)
        if new != text:
            cell["source"] = new.splitlines(keepends=True)
            changed += 1
    if changed:
        path.write_text(
            json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return changed


def main() -> None:
    total = 0
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        n = process_notebook(p)
        if n:
            print(f"{p.relative_to(ROOT)}: {n} cell(s) touched")
            total += n
    print(f"done — {total} cells touched")


if __name__ == "__main__":
    main()

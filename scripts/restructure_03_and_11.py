"""Two notebook restructures:

A. lectures/03-strings-files — split the one-wall file-I/O cell 32 into
   8 markdown-then-code pairs that teach with pathlib.Path + `with` from
   the start.

B. lectures/11-numpy-2 — drop the ~18 cells that re-teach Part 1 material
   and insert a short lead-plus-bridge paragraph pointing to Part 1.

Idempotent via marker sentinels.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load(p: pathlib.Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def _save(p: pathlib.Path, nb: dict) -> None:
    p.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def _cell_text(c: dict) -> str:
    s = c.get("source", [])
    return "".join(s) if isinstance(s, list) else s


def md(text: str, tag: str | None = None) -> dict:
    meta = {"tags": [tag]} if tag else {}
    return {
        "cell_type": "markdown",
        "metadata": meta,
        "source": text.splitlines(keepends=True),
    }


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    }


# ============================================================
# A. 03-strings-files cell 32 split
# ============================================================
SPLIT_MARKER = "fileio-split-pathlib-v1"

SPLIT_CELLS = []

_PAIRS = [
    # (markdown, code)
    (
        f"""<!-- {SPLIT_MARKER} -->
<p class="banner-heading">📄 File I/O in modern Python</p>

File I/O means moving text (or bytes) between your program and the filesystem.
The modern idiom combines two things: <code>pathlib.Path</code> for the path
itself, and the <code>with</code> statement for the open handle. Both guarantee
the file is closed cleanly, even if your code crashes mid-read.
""",
        """from pathlib import Path

# Set up a working directory next to this notebook
workdir = Path("io_demo")
workdir.mkdir(exist_ok=True)
print("Working in:", workdir.resolve())
""",
    ),
    (
        """<p class="banner-heading">✍️ Writing with <code>with</code></p>

Open a file with <code>Path.open(mode)</code> inside a <code>with</code> block.
The <code>"w"</code> mode creates the file (or overwrites it). The handle
closes automatically when the block exits — even if an exception is raised
inside.
""",
        """testfile = workdir / "testfile.txt"
content = "fghij\\naims class\\nRwanda 2025\\nthis is really cool\\n"

with testfile.open("w", encoding="utf-8") as f:
    f.write(content)

print("Wrote", testfile.stat().st_size, "bytes to", testfile)
""",
    ),
    (
        """<p class="banner-heading">📖 Reading a whole file as one string</p>

For small files, <code>Path.read_text()</code> is the shortest form: no handle,
no <code>with</code>, just the content. Use it when you want everything at
once.
""",
        """text = testfile.read_text(encoding="utf-8")
print(repr(text))        # keep the \\n visible
print("---")
print(text)              # rendered with real newlines
""",
    ),
    (
        """<p class="banner-heading">🪄 Reading line by line (the right way)</p>

For files that might be large, iterate the handle directly: Python yields one
line at a time without loading the whole file into memory. Each line keeps its
trailing <code>\\n</code> — use <code>.rstrip()</code> to drop it.
""",
        """with testfile.open("r", encoding="utf-8") as f:
    lines = [line.rstrip("\\n") for line in f]

print(lines)
""",
    ),
    (
        """<p class="banner-heading">➕ Appending vs overwriting</p>

Mode <code>"w"</code> truncates the file to zero bytes before writing.
Mode <code>"a"</code> appends to the end without touching what's already there.
Pick deliberately — <code>"w"</code> on the wrong file destroys data.
""",
        """with testfile.open("a", encoding="utf-8") as f:
    f.write("appended line\\n")

print(testfile.read_text(encoding="utf-8"))
""",
    ),
    (
        """<p class="banner-heading">🔢 Binary mode for non-text data</p>

Text mode decodes bytes into <code>str</code> using an encoding (default
UTF-8 on most systems). For images, PDFs, archives, or any non-text data,
use <code>"rb"</code> / <code>"wb"</code> — Python then gives you raw
<code>bytes</code>.
""",
        """# Write some bytes — the first eight bytes of a PNG file
blob = workdir / "blob.bin"
blob.write_bytes(b"\\x89PNG\\r\\n\\x1a\\n")

# Read them back
header = blob.read_bytes()
print(header, "— type:", type(header).__name__)
""",
    ),
    (
        """<p class="banner-heading">🧭 Path operations with <code>pathlib</code></p>

<code>Path</code> objects compose with <code>/</code>, carry methods like
<code>.exists()</code>, <code>.stat()</code>, <code>.suffix</code>,
<code>.stem</code>, <code>.parent</code>, and iterate directories via
<code>.iterdir()</code> or <code>.glob(pattern)</code>. No
<code>os.path.join</code> needed.
""",
        """print("Exists:    ", testfile.exists())
print("Name:      ", testfile.name)
print("Stem:      ", testfile.stem)
print("Suffix:    ", testfile.suffix)
print("Parent:    ", testfile.parent)
print("Size (B):  ", testfile.stat().st_size)

print("\\nFiles in workdir:")
for p in workdir.iterdir():
    print(" -", p.name)
""",
    ),
    (
        """<p class="banner-heading">⚠️ Handling missing files</p>

Reading a file that doesn't exist raises <code>FileNotFoundError</code>.
Wrap I/O in <code>try/except</code> when the path comes from user input or
an external source — never for control flow when you already know the file
is there.
""",
        """ghost = workdir / "does_not_exist.txt"

try:
    data = ghost.read_text(encoding="utf-8")
except FileNotFoundError:
    print(f"Missing: {ghost}")
except PermissionError:
    print(f"No read permission: {ghost}")
""",
    ),
]

for m_src, c_src in _PAIRS:
    SPLIT_CELLS.append(md(m_src))
    SPLIT_CELLS.append(code(c_src))


def restructure_03() -> tuple[bool, str]:
    p = ROOT / "lectures/03-strings-files.ipynb"
    nb = _load(p)
    # idempotent
    if any(SPLIT_MARKER in _cell_text(c) for c in nb["cells"]):
        return False, "already restructured"
    # find the giant cell 32 by its signature content
    target_idx = None
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "markdown":
            continue
        text = _cell_text(c)
        if len(text) > 3000 and "File I/O" in text and ("readlines" in text or "open(" in text):
            target_idx = i
            break
    if target_idx is None:
        return False, "big cell (file I/O one-wall) not found by signature"
    # delete the big cell + the next bunch of legacy open/close cells
    # heuristic: delete from target_idx until we hit a cell containing
    # 'Key takeaways' or 'banner-end' or an empty closing cell
    end = len(nb["cells"])
    for j in range(target_idx + 1, len(nb["cells"])):
        text = _cell_text(nb["cells"][j])
        if "Key takeaways" in text or "banner-end" in text or "pedagogical-sidebar" in text:
            end = j
            break
    deleted = end - target_idx
    # delete slice [target_idx:end]
    del nb["cells"][target_idx:end]
    # insert the new 16 cells
    for off, cell in enumerate(SPLIT_CELLS):
        nb["cells"].insert(target_idx + off, cell)
    _save(p, nb)
    return True, f"removed {deleted} cells starting at [{target_idx}]; inserted {len(SPLIT_CELLS)} new cells"


# ============================================================
# B. 11-numpy-2 Part 1-duplicate removal + lead paragraph
# ============================================================
P11_MARKER = "part2-lead-v1"

LEAD_CELL_TEXT = f"""<!-- {P11_MARKER} -->
<div class="banner banner-bridge">
<p class="banner-heading">🔗 Part 2 picks up where Part 1 left off</p>

<p>You already know how to create NumPy arrays from lists, with
<code>arange</code> / <code>linspace</code> / <code>zeros</code> /
<code>ones</code>, and how to read their <code>.ndim</code>,
<code>.shape</code>, <code>.size</code>. You can index with
<code>a[i]</code> and <code>a[i, j]</code>, and you've done basic
arithmetic. If any of that feels rusty, re-read
<a href="10-numpy-1.html">Part 1</a> before continuing.</p>

<p>Part 2 goes further on four fronts:</p>

<ol>
<li><strong>File I/O</strong> — writing arrays to disk with
<code>np.savetxt</code> and loading them back with
<code>np.loadtxt</code>.</li>
<li><strong>Advanced indexing</strong> — fancy indexing with integer
arrays, boolean masks, and conditional selection.</li>
<li><strong>Array math and vectorization</strong> — elementwise ops,
<code>dot</code> / <code>@</code>, and why NumPy is 20–100× faster than
list comprehensions.</li>
<li><strong>Broadcasting and dtypes</strong> — the two ideas that let
you write concise, fast, memory-efficient numerical code.</li>
</ol>
</div>
"""

BRIDGE_CELL_TEXT = """<!-- part2-indexing-bridge-v1 -->
<div class="banner banner-bridge">
<p class="banner-heading">🔀 On to advanced indexing</p>

<p>Basic indexing (<code>a[i]</code>, <code>a[i, j]</code>) is Part 1.
Part 2 now shows two patterns that make NumPy worth using over plain
Python lists: <strong>fancy indexing</strong> with arrays of indices, and
<strong>boolean masks</strong> for conditional selection.</p>
</div>
"""


def restructure_11() -> tuple[bool, str]:
    p = ROOT / "lectures/11-numpy-2.ipynb"
    nb = _load(p)
    if any(P11_MARKER in _cell_text(c) for c in nb["cells"]):
        return False, "already restructured"

    # Work out the three index landmarks by content signatures (robust
    # against small cell-count variation):
    cells = nb["cells"]
    def find_cell(predicate, start=0, end=None):
        end = end or len(cells)
        for i in range(start, end):
            if predicate(_cell_text(cells[i])):
                return i
        return -1

    # landmark A: first cell containing a File I/O section heading
    # (savetxt / 'Create a Text File with Data' / etc). Start searching at
    # index 5 so we skip the title / learn-block / TOC / transition cells.
    io_start = find_cell(
        lambda t: "savetxt" in t and ("####" in t or "<h4" in t or "Create a Text File" in t),
        start=5,
    )
    # landmark B: Fancy indexing section — look for the H3/H4 heading, not
    # mere prose mentions in the TOC
    fancy_start = find_cell(
        lambda t: (
            ('id="fancy-indexing"' in t)
            or (t.lstrip().startswith("### Fancy indexing"))
            or (t.lstrip().startswith("### Fancy Indexing"))
        ),
        start=5,
    )
    # landmark C: file-I/O-end — right before fancy_start we insert the bridge
    if io_start < 0 or fancy_start < 0 or io_start > fancy_start:
        return False, f"landmarks not found: io={io_start}, fancy={fancy_start}"

    # Keep cells [0:3] (title, learn-block, TOC)
    # Keep cells [io_start:fancy_start] (file I/O, new Part 2 material)
    # Keep cells [fancy_start:len(cells)] (fancy indexing + math + vectorization + broadcasting)
    # Drop cells [3:io_start] (Part 1 duplicate intro + creation + attributes)
    # Drop cells [io_start_block_end:fancy_start_block_start] — but those are
    # already contiguous from io_start to fancy_start, so nothing to drop between

    head = cells[:3]
    # also drop cells [fancy_start:] — need to specifically find the "Part 1
    # re-teach" among them (indexing-and-reshape cells). But per the plan, we
    # keep everything from fancy_start onward. So:
    io_block = cells[io_start:fancy_start]
    tail = cells[fancy_start:]

    new_cells = (
        head
        + [md(LEAD_CELL_TEXT, tag="h2-break")]
        + io_block
        + [md(BRIDGE_CELL_TEXT, tag="h2-break")]
        + tail
    )
    removed = len(cells) - len(new_cells) + 2  # the +2 is the 2 new cells inserted
    nb["cells"] = new_cells
    _save(p, nb)
    return True, f"restructured: kept head[0:3] + file I/O + fancy-onwards; removed ~{removed} duplicate-Part-1 cells; inserted 2 new lead/bridge cells"


# ============================================================
# main
# ============================================================
def main() -> None:
    ok1, msg1 = restructure_03()
    print(("✓" if ok1 else "·") + f" 03-strings-files: {msg1}")
    ok2, msg2 = restructure_11()
    print(("✓" if ok2 else "·") + f" 11-numpy-2: {msg2}")


if __name__ == "__main__":
    main()

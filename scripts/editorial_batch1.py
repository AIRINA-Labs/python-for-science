"""Editorial batch 1: mechanical fixes + 17 closing bridges + 13 content inserts.

Sources:
- Error-cell fixes: L03 stale len() comments, L16 missing `import os`,
  L17 missing `import os`.
- 17 closing-bridge cells (L00..L17 minus L07 which already has one),
  plus L17 capstone paragraph — drafted by writer agent.
- 8 content-fix inserts (L03 f-strings, L04 branches + remotes, L11
  linalg + aggregations, L12 bar chart, L17 auth + rate-limit) —
  drafted by writer agent.
- 5 lesser-item inserts (L00 WSL + PATH, L02 mutability, L12 pyplot-
  vs-OO, L13 iterator-protocol bridge) — drafted by writer agent.

Idempotent: every inserted cell carries an HTML-comment sentinel
(`<!-- batch1:<key>-v1 -->`). Re-running detects the sentinel and
skips. Error fixes use the raw string match.

Strategy for placement: content inserts land just before the closing-
bridge cell, under an "Appendix / Supplementary material" header.
Closing bridges land immediately before the existing `banner-end`
cell. This keeps the mental model simple and avoids scanning each
notebook's bespoke section hierarchy.
"""

from __future__ import annotations
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SENTINEL_PREFIX = "batch1:"


# ============================================================
# Content: closing bridges (one per lecture, except L07)
# ============================================================
BRIDGES = {
    "00-shell": """The shell is now a place you can navigate, inspect, and automate rather than a prompt that intimidates. That foundation matters because Python itself lives inside the shell: `python`, `pip`, `jupyter`, and every script you will write are invoked the same way, with the same path and environment rules you just learned. L01 picks up there, introducing Python as an interactive language and showing what the interpreter actually does when you type an expression.""",
    "01-intro-python": """Python is now a thing you can run, not just read about — the REPL, scripts, and Jupyter are all paths into the same interpreter. What was missing is the vocabulary to describe the values flowing through it: what `3`, `3.0`, and `"3"` actually *are* to Python, and what happens when you bind them to names. L02 fixes that by walking through the core type system and the semantics of assignment.""",
    "02-variables": """Values have types, names are bindings, and the two are not the same object — that distinction is what makes Python's data model coherent once you start mutating things. The next natural object to study is the string, because it is simultaneously a primitive type, an iterable, and the interface Python uses to talk to the filesystem. L03 covers both: string methods and formatting, then reading and writing files through the same text layer.""",
    "03-strings-files": """Text in memory and text on disk are now the same conversation, mediated by `open` and the string methods you already have. Before layering more Python on top, the workflow needs a safety net: a way to version what you write, undo mistakes, and collaborate. L04 introduces Git for exactly that, framed around the scientific-code use case rather than generic software development.""",
    "04-git": """Your work is now recoverable, inspectable, and shareable — Git turns a directory into a history. With that in place, we can return to Python and tackle the containers that structure almost every real computation: lists, tuples, sets, dicts, and the iteration protocol that unifies them. L05 is that tour, and it is the prerequisite for everything in L06.""",
    "05-containers": """Containers are iterables, and iteration is a protocol, not a loop keyword — that is the hinge that makes `for`, comprehensions, and generators all one idea. L06 turns the key: `for`, `while`, `break`, `continue`, and the control-flow patterns that let you compose iteration with branching. Once those are in hand, functions are the obvious next abstraction.""",
    "06-flow-control": """Flow control is now the glue between data and decisions, and you can express any straight-line algorithm you need. What you cannot yet do is package that logic so it can be reused, imported, or distributed — which is exactly what L07 addresses through functions, modules, and the packaging layer around them.""",
    # L07 skipped — already has a "Looking ahead" banner.
    "08-recursion-lambda": """Recursion and `lambda` round out the functional side of Python: a function can call itself, and a function can be a value. Both are powerful enough to misuse, and both fail in ways that are hard to read without the right tools. L09 is those tools — exceptions, tracebacks, `pdb`, and the debugging habits that separate a stuck afternoon from a five-minute fix.""",
    "09-errors-debugging": """You can now make Python code fail *loudly* and *locally*, which is the prerequisite for trusting any numerical result it produces. L10 opens the scientific-Python stack proper: `numpy` arrays, dtypes, shapes, and the vectorized operations that replace the loops you were writing in L06. This is where Python starts to feel fast.""",
    "10-numpy-1": """Arrays, dtypes, and elementwise operations give you a language for bulk numerical work that is both faster and shorter than loops. L11 pushes further into what makes `numpy` powerful in practice: broadcasting, advanced indexing, axis-aware reductions, and the linear-algebra and random-number interfaces you will actually use in research code.""",
    "11-numpy-2": """You can now express most numerical computations without writing an explicit loop, which means the bottleneck shifts from *computing* a result to *seeing* it. L12 is `matplotlib`: the figure/axes model, the plotting commands that matter, and the conventions that make a plot publishable rather than merely visible.""",
    "12-matplotlib": """Numbers go in, figures come out, and you control every element of what gets drawn. The code producing those figures is starting to accumulate state — data, parameters, styling — and procedural functions are no longer the cleanest container for it. L13 introduces classes and the object-oriented model as the right tool for that complexity.""",
    "13-oop": """Classes give state and behavior a shared name, which is how libraries like `numpy` and `matplotlib` are built internally. L14 returns to iteration with a sharper edge: comprehensions as a compact syntax for building containers, and generators as a way to produce values lazily without holding them all in memory. Both patterns show up constantly in data pipelines.""",
    "14-comprehensions": """Comprehensions compress the common case; generators handle the case where the data does not fit. With arrays, plots, classes, and lazy iteration in hand, you are ready for `pandas` — the library that assumes all of those and builds a tabular, labeled, missing-data-aware abstraction on top. L15 is that library and the data-analysis workflow it enables.""",
    "15-pandas": """DataFrames turn heterogeneous tabular data into something you can slice, group, join, and summarize with a few lines. L16 steps back from data structures to the Python language itself: decorators for wrapping behavior around functions, and context managers for guaranteeing setup and cleanup around blocks. Both are how production scientific code manages resources and cross-cutting concerns.""",
    "16-decorators": """Decorators and `with` blocks are the two syntactic hooks Python gives you for cross-cutting behavior — logging, timing, resource management, caching — without polluting the code they wrap. L17 turns outward: how to get data *into* your Python session from the formats and services the world actually uses, from `csv` and `json` to HDF5, Parquet, and HTTP APIs.""",
}

# L17 gets a capstone instead of a next-lecture bridge.
L17_CAPSTONE = """The eighteen lectures give you a working Python for scientific computing: a language, a numerical stack (`numpy`, `matplotlib`, `pandas`), the engineering scaffolding around it (Git, debugging, OOP, decorators, I/O), and the habits to use them without fighting the tooling. From here, three destinations compound fastest for this audience: `scipy` for the algorithms you will actually call — optimization, integration, signal processing, sparse linear algebra — built on the `numpy` you already know; `pytest` because the moment your research code produces a number someone will cite, you need a mechanical way to check it has not silently broken; and `uv` with a `pyproject.toml` to turn a folder of scripts into an installable, reproducible project your collaborators can run. Apply all of it to your own research code first — a thesis chapter's analysis, a simulation you rewrite cleanly, a personal toolkit you carry between projects — because that is where the fluency actually sets."""


# ============================================================
# Content: Agent 2 inserts (overpromise fixes)
# ============================================================
CONTENT_FIXES = {
    "03-strings-files": [
        ("fstrings", "f-strings — the modern formatting workflow",
         """F-strings (PEP 498) are the modern way to build strings in Python. Three features cover 95% of daily use: interpolation of any expression inside `{...}`, a format spec after `:` for width/precision/thousands separators (same mini-language as `format()`), and a trailing `=` that prints both the expression and its value — invaluable for debugging without rewriting the variable name twice.""",
         """import math
x, n = math.pi, 1_234_567
print(f"x = {x}, 2x = {2*x}")          # interpolation + expressions
print(f"{x:.3f} | {'hits':>10} | {n:,.0f}")  # precision, right-align, thousands
print(f"{x=:.4f}")                     # self-documenting debug print""",
         "python"),
    ],
    "04-git": [
        ("branches", "Branches and merging",
         """Branches let you develop a feature without touching `main`. Create one, switch to it, commit your changes there, then merge back. If both branches edited the same lines, Git marks the conflict with `<<<<<<<`, `=======`, `>>>>>>>` in the file — open it, keep the version you want, remove the markers, then `git add` and `git commit`.""",
         """git branch feature/new-solver          # create branch
git checkout feature/new-solver        # switch to it
# ... edit files ...
git add . && git commit -m "add solver"
git checkout main                      # back to main
git merge feature/new-solver           # fast-forward or 3-way merge
# on conflict: edit files, then: git add <file> && git commit""",
         "bash"),
        ("remotes", "Remotes: clone, push, pull",
         """A remote is a copy of your repo on another machine (usually GitHub). `clone` downloads an existing one; `remote add origin` attaches a new remote to a local repo you already started. The `-u` flag on the first push sets the upstream so later `git push` and `git pull` work with no arguments.""",
         """git clone https://github.com/user/repo.git       # download existing repo
# OR, for a repo you created locally:
git remote add origin https://github.com/user/repo.git
git push -u origin main                           # first push, sets upstream
git pull                                          # fetch + merge remote changes
git push                                          # upload new commits""",
         "bash"),
    ],
    "11-numpy-2": [
        ("linalg", "`numpy.linalg` — the four operations you actually use",
         """`numpy.linalg` covers the four operations you reach for daily. Use `solve(A, b)` to solve $Ax=b$ — it's faster and more numerically stable than forming `inv(A) @ b`, which should be avoided unless you genuinely need the inverse matrix itself. `eig` returns eigenvalues and eigenvectors as columns; `norm` defaults to the L2 (Euclidean) norm.""",
         """import numpy as np
A = np.array([[4., 1., 2.], [1., 3., 0.], [2., 0., 5.]])
b = np.array([7., 4., 9.])
x = np.linalg.solve(A, b)              # preferred over inv(A) @ b
w, V = np.linalg.eig(A)                # w: eigenvalues, V[:, i]: eigenvector i
print(x, "residual:", np.linalg.norm(A @ x - b))
print("eigvals:", w)""",
         "python"),
        ("aggregations", "Aggregations along an axis",
         """Aggregations collapse an array along an axis. With no `axis`, they collapse everything to a scalar. `axis=0` collapses rows (one result per column); `axis=1` collapses columns (one result per row). The mnemonic: `axis=k` means "the axis that disappears." This is the single most common NumPy stumble — always print `shape` to check.""",
         """import numpy as np
X = np.array([[1., 2., 3.],
              [4., 5., 6.]])
print(X.mean())            # scalar: 3.5
print(X.mean(axis=0))      # per column: [2.5, 3.5, 4.5], shape (3,)
print(X.mean(axis=1))      # per row:    [2., 5.],       shape (2,)
print(X.std(axis=0), X.min(axis=1), X.max(), X.sum(axis=0))""",
         "python"),
    ],
    "12-matplotlib": [
        ("barchart", "Grouped bar chart with error bars",
         """Grouped bar charts compare several conditions across several trials. The trick is to offset each group by a fraction of the bar width. Pass `yerr` to show measurement uncertainty (standard deviation or standard error, labeled in the caption), and always label axes with units.""",
         """import numpy as np, matplotlib.pyplot as plt
conditions = ["A", "B", "C", "D"]
trials = {"Trial 1": [2.1, 3.4, 2.8, 4.0],
          "Trial 2": [2.3, 3.1, 3.0, 4.2],
          "Trial 3": [2.0, 3.5, 2.9, 4.1]}
err = [0.1, 0.15, 0.12, 0.18]
x = np.arange(len(conditions)); w = 0.25
fig, ax = plt.subplots()
for i, (label, vals) in enumerate(trials.items()):
    ax.bar(x + (i - 1) * w, vals, w, yerr=err, capsize=3, label=label)
ax.set_xticks(x, conditions); ax.set_xlabel("Condition")
ax.set_ylabel("Signal (mV)"); ax.legend(); plt.show()""",
         "python"),
    ],
    "17-data-apis": [
        ("auth", "Authentication with bearer tokens",
         """Protected endpoints require a bearer token in the `Authorization` header. Never hard-code tokens in notebooks — keep them in a `.env` file (added to `.gitignore`) and load them with `python-dotenv`, then read via `os.getenv`. This pattern keeps secrets out of version control and lets the same code run locally and in CI with different credentials.""",
         """import os, requests
from dotenv import load_dotenv        # pip install python-dotenv
load_dotenv()                         # reads .env in cwd into os.environ
token = os.getenv("API_TOKEN")
if token is None:
    raise RuntimeError("API_TOKEN not set — check your .env file")
r = requests.get("https://api.example.com/v1/data",
                 headers={"Authorization": f"Bearer {token}"}, timeout=10)
r.raise_for_status()""",
         "python"),
        ("ratelimit", "Rate limits and exponential backoff",
         """APIs return HTTP 429 when you exceed their rate limit. Well-behaved clients read the `Retry-After` header (seconds to wait) and back off exponentially when it's missing. Cap the retry count so a persistently failing server doesn't loop forever, and break out immediately on success or on non-retryable errors.""",
         """import time, requests
def get_with_backoff(url, max_retries=5):
    for attempt in range(max_retries):
        r = requests.get(url, timeout=10)
        if r.status_code != 429:
            r.raise_for_status(); return r
        wait = float(r.headers.get("Retry-After", 2 ** attempt))
        time.sleep(wait)
    raise RuntimeError(f"rate-limited after {max_retries} retries")""",
         "python"),
    ],
}


# ============================================================
# Content: Agent 4 lesser-item inserts
# ============================================================
LESSER_ITEMS = {
    "00-shell": [
        ("wsl", "Windows users: get a real shell via WSL",
         """Mac and Linux readers already have a Unix shell — skip ahead. Windows readers: the rest of this course assumes `bash`, standard POSIX tools, and a package manager that doesn't fight you. The cleanest way to get that on Windows is WSL2 (Windows Subsystem for Linux), which runs a real Ubuntu kernel under Windows. Open PowerShell as administrator and run the one-liner below. Reboot when prompted, then launch "Ubuntu" from the Start menu and set a username/password. From that terminal, every subsequent command in this course works unchanged.""",
         """# In an elevated PowerShell (run as admin), then reboot:
wsl --install
# After reboot, launch Ubuntu from Start menu; set user/pass.
# Verify you're in Linux now:
uname -a   # should print "Linux ... x86_64 GNU/Linux\"""",
         "bash"),
        ("path-env", "`$PATH`, environment variables, and `.bashrc`",
         """Environment variables are key-value pairs the shell passes to every process it spawns. `$PATH` is the one you'll touch most: a colon-separated list of directories the shell searches, left-to-right, when you type a command. If two Pythons are installed, the one earlier in `$PATH` wins — which is exactly how a cluster node ends up running the wrong interpreter. `env` lists everything currently exported; `export` sets a variable for the current session; edits to `~/.bashrc` (or `~/.zshrc` on macOS) make them persist across logins. Prepending a directory to `$PATH` is the standard way to pin a specific Python for a job.""",
         """echo $PATH                                   # see the search order
env | head                                   # all exported variables
export FOO=bar                               # session-only
echo $FOO                                    # -> bar
which python                                 # which binary wins today
echo 'export PATH="$HOME/miniconda3/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc                             # reload without re-login
which python                                 # should now resolve to miniconda""",
         "bash"),
    ],
    "02-variables": [
        ("mutability", "Mutability, identity, and aliasing",
         """Python variables are names bound to objects, not boxes holding values. Two names can point to the same object — this is called aliasing, and it bites hard with mutable types (`list`, `dict`, `set`). `id(x)` returns the object's memory address; `a is b` tests whether two names point to the *same* object; `a == b` tests whether their contents are equal. Immutable types (`int`, `str`, `tuple`, `None`) sidestep the issue because you can't mutate them in place — any "change" rebinds the name to a new object. One consequence: compare against `None` with `is`, never `==`, because `None` is a singleton and identity is both faster and immune to overridden `__eq__`.""",
         """a = [1, 2]
b = a                 # b is NOT a copy; it's the same list
b.append(3)
print(a)              # [1, 2, 3]  -- a changed too
print(a is b, id(a) == id(b))   # True True

c = a[:]              # shallow copy; now a different object
print(a is c, a == c) # False True

x = None
if x is None:         # idiomatic; do NOT write x == None
    pass""",
         "python"),
    ],
    "12-matplotlib": [
        ("pyplot-vs-oo", "pyplot state machine vs object-oriented API",
         """`matplotlib` ships two interfaces and most tutorials mix them without saying so. The **state-machine API** (`plt.plot`, `plt.xlabel`, `plt.title`) tracks a "current figure" and "current axes" in global state, mirroring MATLAB. The **object-oriented API** returns `Figure` and `Axes` objects explicitly: `fig, ax = plt.subplots()`, then `ax.plot(...)`, `ax.set_xlabel(...)`. For a throwaway one-panel plot the state machine is fine. For anything with subplots, shared axes, custom layouts, or code you'll reread in six months, use the OO API — it scales, composes, and makes the figure's structure visible in the code. We'll default to OO from here on.""",
         """import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(0, 2*np.pi, 200)

# State-machine style
plt.plot(x, np.sin(x))
plt.xlabel("x"); plt.title("sin(x)")
plt.show()

# Object-oriented style (preferred)
fig, ax = plt.subplots()
ax.plot(x, np.sin(x))
ax.set_xlabel("x"); ax.set_title("sin(x)")
plt.show()""",
         "python"),
    ],
    "13-oop": [
        ("iter-protocol", "Previewing L14: the iterator protocol",
         """Before we close this lecture: the `for` loop is syntactic sugar over the **iterator protocol**, two dunder methods any class can implement. `__iter__` returns an iterator object (often `self`); `__next__` returns the next value or raises `StopIteration` to signal the end. Once a class defines both, it works with `for`, `list(...)`, comprehensions, and unpacking — the same machinery `range` and `dict.items()` use. Writing iterators as classes is verbose, though: you manage state by hand and remember to raise `StopIteration`. In L14 we'll see `yield` and generators as a drop-in, far cleaner way to express exactly the same protocol.""",
         """class Fib:
    def __init__(self, n): self.n, self.a, self.b, self.i = n, 0, 1, 0
    def __iter__(self): return self
    def __next__(self):
        if self.i >= self.n: raise StopIteration
        self.i += 1
        self.a, self.b = self.b, self.a + self.b
        return self.a

print(list(Fib(8)))   # [1, 1, 2, 3, 5, 8, 13, 21]""",
         "python"),
    ],
}


# ============================================================
# Helpers
# ============================================================

def make_markdown_cell(sentinel_key: str, body: str) -> dict:
    sentinel = f"<!-- {SENTINEL_PREFIX}{sentinel_key}-v1 -->\n"
    src = sentinel + body
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": src.splitlines(keepends=True),
    }


def make_code_cell(code: str) -> dict:
    return {
        "cell_type": "code",
        "metadata": {},
        "source": code.splitlines(keepends=True),
        "execution_count": None,
        "outputs": [],
    }


def bridge_cell(slug: str, bridge_text: str) -> dict:
    body = f"""<div class="banner banner-bridge">
<p class="banner-heading">→ Looking ahead</p>

{bridge_text}

</div>
"""
    return make_markdown_cell(f"bridge-{slug}", body)


def capstone_cell(text: str) -> dict:
    body = f"""<div class="banner banner-summary">
<p class="banner-heading">🎓 Course capstone — where to go from here</p>

{text}

</div>
"""
    return make_markdown_cell("capstone-l17", body)


def content_header_cell(stem: str) -> dict:
    """Section-break header before the first insert of a notebook."""
    body = f"""---

## Appendix — material added in editorial pass
"""
    return make_markdown_cell(f"appendix-header-{stem}", body)


def content_block(sentinel_key: str, heading: str, prose: str, code: str, lang: str) -> list[dict]:
    md = f"""### {heading}

{prose}
"""
    md_cell = make_markdown_cell(sentinel_key, md)
    if lang == "bash":
        wrapped = "\n".join(f"!{line}" if line and not line.startswith("#") else line
                            for line in code.splitlines())
        code_cell = make_code_cell(wrapped)
    else:
        code_cell = make_code_cell(code)
    return [md_cell, code_cell]


def has_sentinel(nb: dict, key: str) -> bool:
    needle = f"{SENTINEL_PREFIX}{key}-v1"
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        if needle in text:
            return True
    return False


def find_banner_end(nb: dict) -> int | None:
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "markdown":
            continue
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        if "banner-end" in text:
            return i
    return None


# ============================================================
# Error-cell fixes
# ============================================================

def fix_errors(notebook: str) -> int:
    """Return number of edits applied."""
    path = ROOT / notebook
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = 0

    if notebook == "lectures/03-strings-files.ipynb":
        # Stale len() output comments: "returns 37" and "returns 36" -> actual 33.
        for cell in nb["cells"]:
            if cell["cell_type"] not in ("code", "markdown"):
                continue
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            new = text
            new = new.replace("returns 37", "returns 33")
            new = new.replace("returns 36", "returns 33")
            # Remove the stray French comment residue on the \n demo.
            new = new.replace("# returns 'Un petit pas pour l'homme...'", "")
            if new != text:
                cell["source"] = new.splitlines(keepends=True)
                changed += 1

    elif notebook == "lectures/16-decorators.ipynb":
        # Last suppress_errors example crashes on NameError: os not imported.
        # Add `import os` at top of the first code cell that uses `os.` without
        # already importing it.
        for cell in nb["cells"]:
            if cell["cell_type"] != "code":
                continue
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            if ("os.remove(" in text or "os.path." in text) and "import os" not in text:
                cell["source"] = ("import os\n" + text).splitlines(keepends=True)
                # also clear any baked-in error outputs
                cell["outputs"] = []
                cell["execution_count"] = None
                changed += 1
                break

    elif notebook == "lectures/17-data-apis.ipynb":
        for cell in nb["cells"]:
            if cell["cell_type"] != "code":
                continue
            src = cell.get("source", [])
            text = "".join(src) if isinstance(src, list) else src
            if ("os.getenv(" in text or "os.environ" in text or "os.remove(" in text) and "import os" not in text:
                cell["source"] = ("import os\n" + text).splitlines(keepends=True)
                cell["outputs"] = []
                cell["execution_count"] = None
                changed += 1
                break

    if changed:
        path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed


# ============================================================
# Insert content inserts + closing bridges into a notebook
# ============================================================

def process_lecture(stem: str) -> dict:
    """Insert content + bridge for a single lecture. Returns {counter: int}."""
    path = ROOT / f"lectures/{stem}.ipynb"
    nb = json.loads(path.read_text(encoding="utf-8"))

    insertions = []  # list of cell dicts to append (before banner-end)

    # Content fixes
    for key, heading, prose, code, lang in CONTENT_FIXES.get(stem, []):
        sent = f"fix-{stem}-{key}"
        if not has_sentinel(nb, sent):
            insertions.extend(content_block(sent, heading, prose, code, lang))

    # Lesser items
    for key, heading, prose, code, lang in LESSER_ITEMS.get(stem, []):
        sent = f"lesser-{stem}-{key}"
        if not has_sentinel(nb, sent):
            insertions.extend(content_block(sent, heading, prose, code, lang))

    # If any insertions AND no appendix header yet, prepend one.
    if insertions and not has_sentinel(nb, f"appendix-header-{stem}"):
        insertions.insert(0, content_header_cell(stem))

    # Closing bridge (L17 is capstone)
    bridge_text = BRIDGES.get(stem)
    if stem == "17-data-apis":
        if not has_sentinel(nb, "capstone-l17"):
            insertions.append(capstone_cell(L17_CAPSTONE))
    elif bridge_text is not None:
        if not has_sentinel(nb, f"bridge-{stem}"):
            insertions.append(bridge_cell(stem, bridge_text))

    if not insertions:
        return {"inserted": 0}

    end_idx = find_banner_end(nb)
    if end_idx is None:
        # Append at end if there's no banner-end.
        nb["cells"].extend(insertions)
    else:
        nb["cells"][end_idx:end_idx] = insertions

    path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"inserted": len(insertions)}


# ============================================================
# Main
# ============================================================

def main() -> None:
    errors_fixed = 0
    for nb_path in ["lectures/03-strings-files.ipynb",
                    "lectures/16-decorators.ipynb",
                    "lectures/17-data-apis.ipynb"]:
        n = fix_errors(nb_path)
        if n:
            print(f"error fix: {nb_path}  {n} cell(s)")
            errors_fixed += n

    lectures = [
        "00-shell", "01-intro-python", "02-variables", "03-strings-files",
        "04-git", "05-containers", "06-flow-control",
        # L07 skipped — has its own Looking-ahead banner.
        "08-recursion-lambda", "09-errors-debugging",
        "10-numpy-1", "11-numpy-2", "12-matplotlib",
        "13-oop", "14-comprehensions", "15-pandas",
        "16-decorators", "17-data-apis",
    ]

    total_inserted = 0
    for stem in lectures:
        result = process_lecture(stem)
        n = result["inserted"]
        total_inserted += n
        print(f"  {stem}: {n} cell(s)")

    print(f"\ndone — {errors_fixed} error-cell edits, {total_inserted} cells inserted")


if __name__ == "__main__":
    main()

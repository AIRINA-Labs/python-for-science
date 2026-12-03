# CONTENT_AUDIT_EDITORIAL_BATCH2.md — hand-review of the remaining 19 notebooks

2026-12-03. Five `writer`-cap subagents read batches of 3–4 notebooks each. Summary of findings below, with the clear factual/typo fixes applied in this PR and the rest flagged for the author's editorial pass.

Severity: **CRITICAL** (wrong or broken) · **IMPORTANT** (outdated, misleading, pedagogical regression) · **MINOR** (typo, style, phrasing).

## Headline numbers across batches 1 + 2

| Metric | Count |
|--------|-------|
| Lectures/supplements reviewed in-depth | 23 / 23 |
| Total findings produced by hand-review | ~160 |
| Clear factual fixes applied in this PR | 29 |
| Items flagged for author approval | ~130 |
| Lectures with zero factual issues | 0 (all have at least typos) |
| Most structurally damaged | 01-intro-python (sprawl, duplicates), 09-errors-debugging (ordering), 12-matplotlib (dated pyplot) |

---

## Batch A — lectures 01, 03, 04, 05

### 01-intro-python — ~14 findings

The "intro to everything" lecture tries to cover history, Jupyter, help, data types, lists, tuples, dicts, pandas DataFrames, syntax, control flow, functions, modules, NumPy, Matplotlib all at once. Pedagogically incoherent (NumPy and pandas before `for` loops). Multiple duplicates (TOC, learning objectives, "Programming Structures" section at cells 112 AND 113).

Top items:
- **CRITICAL** cell 4 — Python 2 vs 3 comparison section. Python 2 EOL was 2020 — this is dead weight in 2026. Delete subsection 0.3.
- **CRITICAL** cell 57 — unmotivated 40-line DataFrame tutorial crashing into a "basic Python" lecture before the student has seen a `for` loop. Delete or trim to a 2-line teaser pointing at Lecture 15.
- **CRITICAL** cell 83 — `from pylab import *` is the most-deprecated import in modern scientific Python. Replace with `import matplotlib.pyplot as plt`.
- **IMPORTANT** cell 4 — IE browser joke is from 2015; IE was retired in 2022. Delete.
- **IMPORTANT** cells 18, 19 — "the result is 1.5 in Python 3.4 but 1 in 2.7" — same Python 2 ghost. Rewrite.
- **IMPORTANT** cells 42–47 — shadowing builtin `list` by naming a variable `List`.
- **IMPORTANT** cells 101–103 — `np.random.rand`, `randn` legacy API. Use `default_rng()`.
- **IMPORTANT** cells 112 vs 113 — "Programming Structures" section appears twice back-to-back.
- **MINOR** cells 66–67 — `pythagorus` misspelled → `pythagoras`; docstring promises hypotenuse but returns `(x, y, r)` triple.

### 03-strings-files — ~14 findings

Two-part lecture (strings + files). Weaknesses: formatting section teaches `.format()` as primary (f-strings have been default since 3.6 / 2016); file-I/O prose is a copy-paste wall ([32]); several comments contradict the code they describe.

Top items:
- **CRITICAL** cell 16 — markdown says `len(ch)` returns 37, code comment says 36, actual answer is 33.
- **CRITICAL** cell 18 — comment in English contradicts French string (stale copy from an earlier French version).
- **CRITICAL** cell 20 — three bugs: double space, output comment claims euros/currency confusion.
- **CRITICAL** cell 32 — entire file-I/O tutorial in one giant markdown cell with embedded HTML "code". Student can't execute anything.
- **IMPORTANT** cells 21, 24 — docs links point at `docs.python.org/2/...` (Python 2 docs).
- **IMPORTANT** cell 29 — "regular expressions are extensions of the `str()` function" — wrong.
- **IMPORTANT** cells 24–29 — entire formatting section leads with `%` and `.format()`, treats f-strings as afterthought.
- **IMPORTANT** cell 32 — teaches `open()`/`close()` before `with`, then introduces `with` later. Backwards.
- **IMPORTANT** cells 37–47 — every file example uses bare `open`/`close`, teaching the anti-idiom.

### 04-git — ~14 findings

Hands-on Git walkthrough. Pedagogically solid frame. Main weaknesses: uses `master` everywhere (Git 2.28+ initializes `main`), no `.gitignore` coverage (critical gap for a Python scientific course), one critical factual error on `git revert`.

Top items:
- **CRITICAL** cells 9, 13, 18, 20, 21 — every trace shows `master`. GitHub/GitLab/Git since 2020 default to `main`.
- **CRITICAL** cell 34 — explanation of `git revert abc456` actually describes `git reset`. `git revert` creates a NEW commit that undoes the changes introduced by the named commit — it does not rewind to that commit's state.
- **CRITICAL** cell 20 — teaches `git commit -am` on a file just `git add`-ed. The `-a` only stages modifications to tracked files, not newly-added files.
- **IMPORTANT** missing — no `.gitignore` coverage. Students will commit `__pycache__/`, `.ipynb_checkpoints/`, venvs, datasets immediately.
- **IMPORTANT** cells 30, 33 — teaches `git checkout -- README.md` as undo. Git 2.23+ recommends `git restore README.md`.
- **MINOR** cell 7 — typo "recommanded" → "recommended".
- **MINOR** cell 4 — "Decentralized CVS (dcvs)" — typo for "DVCS" or non-existent project.

### 05-containers — ~14 findings

Tour of the four containers. Lists/dicts full treatment; tuples/sets deliberately marked out of scope at cell 40 — contradicts learning objectives at cell 1. Opens with exercises before material.

Top items:
- **CRITICAL** cell 15 — `help(voltage.sort())` calls the method (returns `None`), then asks for help on `None`. Fix: `help(voltage.sort)` (no parens). Also: mutates `voltage` as a side effect of loading help.
- **CRITICAL** cell 20 — `x_rev = x.reverse()` assigns `None` (reverse mutates in place and returns None). Comment claims the same result as `x[::-1]`.
- **CRITICAL** cell 40 — "we will not cover tuple and set objects" contradicts learning objectives.
- **IMPORTANT** cells 3, 4, 5 — exercises appear before any teaching.
- **MINOR** cell 19 — `list(['Monday', ...])` wraps a list in `list()` (redundant).
- **MINOR** cell 16 — calls nested lists "multi-dimensional lists" — students will conflate with NumPy.

**Good things worth preserving across batch A.** The on-ramp through `help()`/`?`/`??`/`dir`/`__doc__` in 01; the `.append` vs `.extend` contrast; sequential practical structure in 04 with step-numbered boxes; real-world container scenario in 05.

---

## Batch B — lectures 06, 07, 08, 09

### 06-flow-control — ~15 findings

Bottom-up tour of `if`/`while`/`for`/comprehensions/`break`/`continue`. Pedagogy is clear, voice consistent. Main weaknesses: exercises precede material, `enumerate` promised but never developed, `nested loops` promised but never discussed.

Top items:
- **CRITICAL** cells 29–30 — `zip` and dict iteration are the only places tuple-unpacking in a `for` header appears — never introduced.
- **IMPORTANT** cell 1 — objectives promise `enumerate` + nested loops but neither is developed.
- **IMPORTANT** cells 3–5 — practice block placed before any instruction (reads "write a list comprehension" before term is defined).
- **IMPORTANT** cell 36 — duplicate fenced code block of cell 37.
- **IMPORTANT** cell 13 — indentation bug in `else` branch (8 spaces instead of 4) in a flow-control lecture.
- **MINOR** cell 11 — comment "x does not exceed 100" when test is `x > 70`.
- **MINOR** cells 20, 21 — never mentions `x += 1`.

### 07-functions — ~15 findings

The longest (87 cells). Overloaded — recursion and lambda sections duplicate Lecture 8 verbatim. Several factual/stylistic issues.

Top items:
- **CRITICAL** cell 2 — TOC corrupted (entries 3–6 duplicate 0.5.1 sub-points).
- **CRITICAL** cells 38–48 — recursion+lambda content duplicates Lecture 8 cells 11–21 verbatim.
- **CRITICAL** cells 24, 61 — `PI = 3.14` for a math/physics/eng audience. Use `from math import pi`.
- **CRITICAL** cells 80–84 — package import cells that `ModuleNotFoundError` because the package was never created.
- **IMPORTANT** cells 22, 24, 61 — three live `input()` calls block top-to-bottom execution.
- **IMPORTANT** cell 26 — `tabulate` uses `while x <= upperBound: x += h` which accumulates float error. Should be `for i in range(numSteps+1): x = lower + i*h`.
- **IMPORTANT** cells 50, 53 — teaches `global` as escape hatch without mentioning `nonlocal` or that mutating globals is a code smell.
- **MINOR** cells 15+ — camelCase `tableMultiplication`, `squareArea` etc. breaks PEP 8 snake_case convention.
- **MINOR** cells 55, 59 — parameter named `kargs` instead of `kwargs`.

### 08-recursion-lambda — ~15 findings

Short, focused (27 cells). Problem: duplicates Lecture 7 cells 38–48 wholesale.

Top items:
- **CRITICAL** overall — duplicates recursion+lambda content from Lecture 7. One of them should be removed.
- **CRITICAL** cell 13 — LaTeX bug: `F(n)=F(n-1)+F(n-2) for \quad n\ge2` has unescaped "for" inside math mode. Needs `\text{for }`.
- **IMPORTANT** cell 1 — `map()` and `filter()` promised in objectives, never shown in code.
- **IMPORTANT** cells 11–12 — exponential naive Fibonacci defined and called but never explained WHY it's slow.
- **IMPORTANT** cell 17 — `sorted_names` computed but never printed.
- **MINOR** cells 19, 20 — `double = lambda x: x * 2` defined three times.
- **MINOR** cell 8 — leading-whitespace indent bug in fenced block.

### 09-errors-debugging — ~16 findings

Covers error types, `try`/`except`/`else`/`finally`, `raise`, custom exceptions, `pdb`. Has the worst structural problems of batch B.

Top items:
- **CRITICAL** cells 1, 3 — transition-bridge cells placed before the content they bridge.
- **CRITICAL** cell 7 — `IOError` listed as common exception. Since Python 3.3, `IOError` is an alias for `OSError`. Modern code catches `FileNotFoundError` (subclass of `OSError`).
- **CRITICAL** cell 34 — stray triple-backtick fence breaks markdown from that point.
- **IMPORTANT** missing — no TOC cell (other lectures all have one).
- **IMPORTANT** cells 20, 23, 26, 29 — `else:` and `finally:` example blocks have real action commented out. Explanations describe what runs; what runs is `# comment` only.
- **IMPORTANT** cell 8 — one enormous markdown dump mixing 7 subsections.
- **MINOR** cell 10 — typo "technical not necessary" → "technically not necessary".
- **MINOR** cell 54 — key takeaways miss `breakpoint()` (modern replacement for scattered `print()`).

---

## Batch C — lectures 11, 12, 13, 14

### 11-numpy-2 — ~15 findings

Pedagogically confused: title says "Part 2" but cells 12–45 re-teach Part 1 material (array creation, attributes, indexing). Real Part 2 content (ufuncs, broadcasting) starts at cell 47. Dated code throughout.

Top items:
- **CRITICAL** cell 40 — `np.random.randint` uses legacy global RNG. Use `np.random.default_rng()`.
- **CRITICAL** cell 44 — `mask = (range_arr > 5) * (range_arr < 7.5)` uses `*` for boolean AND. Use `&`.
- **CRITICAL** cell 51 — `.dot()` and `np.dot()` as primary matrix multiplication. NumPy 2.x: `@` (PEP 465) is the canonical.
- **CRITICAL** cells 62–66 — "To get a vectorized version of Theta we can use np.vectorize" is actively misleading (NumPy docs: "`vectorize` is provided primarily for convenience, not for performance").
- **IMPORTANT** cell 21 — `(2 \text{ rows} \times 3 ...)` parentheses instead of `$...$` — renders as literal text.
- **IMPORTANT** cells 31+ — fence mismatch swallows subsequent sections.
- **MINOR** many cells — `import numpy as np` repeated 10+ times.
- **MINOR** cells 23–31 — code examples duplicated as fenced markdown then re-executed as cells.

### 12-matplotlib — ~15 findings

Right surface area but dated pyplot (2015-ish). `plt.figure()+plt.subplot(111)` where modern `fig, ax = plt.subplots()` should be canonical.

Top items:
- **CRITICAL** cells 19+ — `plt.figure(); plt.subplot(111); plt.plot(...)` dated MATLAB-style API. Modern: `fig, ax = plt.subplots(); ax.plot(...)`.
- **CRITICAL** cells 43, 45 — `np.random.randn` / `np.random.normal` legacy global RNG. Use `default_rng()`.
- **CRITICAL** cell 49 — `Axes3D(fig)` deprecated since matplotlib 3.4. Use `fig.add_subplot(111, projection='3d')`.
- **IMPORTANT** cells 3, 4 — practice exercises placed before any content.
- **IMPORTANT** cell 45 — scatter plot creates two overlapping axes.
- **IMPORTANT** cell 59 — key takeaways treat `plt.subplot()` and `fig, axes = plt.subplots()` as equivalents. They're not.

### 13-oop — ~14 findings

The strongest of batch C. Tight progression. Main issues: duplicate `Dog` class (cells 24 and 36), empty Exercise 3 solution, `import math` inside a method.

Top items:
- **CRITICAL** cell 45 — Exercise 3 solution block is empty.
- **IMPORTANT** cell 24 vs 36 — `Dog` class defined twice (second definition silently loses `fetch`).
- **IMPORTANT** cell 29 — never shows `@property`, which is Python's canonical mechanism for controlled attribute access.
- **IMPORTANT** cell 32 — `Vector.__eq__` compares without `isinstance(other, Vector)` check.
- **IMPORTANT** cell 41 — Exercise 1 solution contains `<span></span>` HTML residue inside code fence.
- **MINOR** cell 26 — `import math` inside `area` method (bad style).

### 14-comprehensions — ~14 findings

Short, focused, correct. Progression is right. Main gap: hand-wave on "Python optimizes [comprehensions] internally".

Top items:
- **CRITICAL** cell 33 — FizzBuzz exercise text contradicts itself ("divisible by both 3 and 5 (i.e., FizzBuzz numbers)" — classically it's "or").
- **CRITICAL** cell 41 — Exercise 4 solution block is empty.
- **IMPORTANT** cell 5 — vague "faster because Python optimizes it internally" — replace with the real reason (LIST_APPEND bytecode, no attribute lookup).
- **MINOR** cells 35, 39 — solution blocks contain `<span></span>` HTML residue.

---

## Batch D — lectures 16, 17 + supplements

### 16-decorators — ~12 findings

Well-sequenced. 14 code cells reconstructed cleanly after prior PR. Remaining issues: run-on markdown fences, `<span></span>` residue, `time.time()` where `time.perf_counter()` is now Python-standard.

Top items:
- **CRITICAL** cell 54 — Exercise-3 solution contains two literal `<span></span>` tags inside the Python fenced block.
- **CRITICAL** cell 56 — Exercise-4 solution is empty.
- **IMPORTANT** cell 20 — "complete decorator recipe" fenced block is a single run-on line (newlines missing).
- **IMPORTANT** cells 14, 36, 45, 48 — numbered lists / bullet lists collapsed into one paragraph.
- **MINOR** cells 13, 15, 18, 35 — all timing demos use `time.time()`. Python docs now recommend `time.perf_counter()`.

### 17-data-apis — ~12 findings

JSON → CSV → YAML/TOML → requests → pipeline-to-pandas. Logical flow. Main risks: live API dependency, awkward TOML dance, empty Exercise 4.

Top items:
- **CRITICAL** cell 46 — Exercise 3 has a broken link (stray period on URL).
- **CRITICAL** cell 54 — Exercise-4 solution is empty.
- **CRITICAL** cells 48, 50, 52 — exercise solutions contain literal `<span></span>` tags inside fenced Python blocks.
- **IMPORTANT** cell 32 — `requests.get` with no timeout — hangs kernel if API down.
- **IMPORTANT** cell 27 — `tomllib.load(io.BytesIO(toml_string.encode()))` when `tomllib.loads(toml_string)` exists since 3.11.

### lab-prerequisites — ~12 findings

Inherited from ML-course lineage. Everything above the `uv` sidebar is stale (Python 3.10 recommendation, TF 2.7 instructions, M1-specific 2021 workarounds, wrong `git clone` URL).

Top items:
- **CRITICAL** cell 5 — `git clone https://github.com/ML-course/master.git` is from the wrong course entirely.
- **CRITICAL** cell 4 — TensorFlow install section (not used anywhere in lectures 0–17).
- **CRITICAL** cell 1 — "Python 3.10 or later" should be "Python 3.13".
- **IMPORTANT** cell 2 — Apple M1 install block is 2021-era advice.
- **IMPORTANT** cell 3 — conda-env example uses `python=3.10`.

### lab-0 — ~13 findings

Dense Jupyter cheat-sheet. Reclassification of 7 code→markdown cells in prior PR landed correctly. Remaining: deprecated HTML (`<font>`), broken external URLs, Python 2 `print s`.

Top items:
- **CRITICAL** cell 38 — `Image("images\logo-python.png")` uses Windows backslash. Fails silently on macOS/Linux.
- **CRITICAL** cells 47, 48, 50, 51 — `<font color=...>` is HTML4, removed from HTML5.
- **IMPORTANT** cells 74, 75 — Python code block uses `print s` (Python 2 syntax).
- **IMPORTANT** cells 84, 85 — `https://source.unsplash.com/random` deprecated by Unsplash in mid-2024.

---

## Batch E — challenges 1, 2, 3

### challenge-1 — ~14 findings

Single-cell dump of 45 numbered exercises. Weak scaffolding (no stubs, no asserts). Many problem statements ambiguous.

Top items:
- **CRITICAL** cell 0 — banner wrapped in backticks, renders as inline code.
- **CRITICAL** overall — zero scaffolding (no stub signatures, no example cells).
- **IMPORTANT** item 24, 25 — `convert_to_third_person`, `make_ing_form` under-specified.
- **IMPORTANT** items 32–38 — presuppose a text file that the notebook never provides.
- **IMPORTANT** item 44 — conflates generation (Catalan) and verification (stack-based) of balanced brackets.

### challenge-2 — ~12 findings

25 questions with explicit L1/L2/L3 tagging. Format more consistent. But level ordering is broken.

Top items:
- **CRITICAL** overall — Q23, Q24, Q25 are tagged L1 but sit at the end after L3.
- **CRITICAL** Q24 — asks students to document `raw_input()`. Removed in Python 3.0 (PEP 3111, 2008). For a Python 3.13 course this is wrong.
- **IMPORTANT** Q4 — expected output is list of strings, not ints. Spec silent on cast.
- **IMPORTANT** Q6 — LaTeX uses `\[...\]` instead of `$$`; expected output is rounded but spec never says round.

### challenge-3 — ~14 findings

15 problems, no level tags. Second block (Sudoku, N-Queens, 0/1 Knapsack, TSP, Word Break) is substantive algorithms set. Front matter is sloppy.

Top items:
- **CRITICAL** cell 0 — broken heading stack: duplicate H1, orphan sentence "Here is the given text in proper markdown…" (LLM preprocessing residue).
- **IMPORTANT** Problem 1 (perfect numbers) — says "sum of its divisors" but examples sum *proper* divisors.
- **IMPORTANT** Problem 10 — "one pass insertion sort" misnomer (it's binary insertion sort).
- **IMPORTANT** no level tags, no completion-time estimates on 15 problems where some are 30-min and some are 3-hour projects.

# CONTENT_AUDIT_EDITORIAL.md — hand-review of 4 representative lectures

2026-12-03. Reviewer: `writer` cap, reading the four flat-text dumps top-to-bottom. Target audience: university students in math / physics / engineering / data science. Target Python: 3.13.

Severities: **CRITICAL** (wrong or broken) · **IMPORTANT** (outdated, misleading, or pedagogical regression) · **MINOR** (typo / style / phrasing).

### 00-shell.ipynb

**Overall shape.** The lecture introduces the Unix shell through a hands-on hearing-test dataset. It moves from kernel/shell concepts through navigation, file ops, wildcards, pipes, redirection, and `find`/`grep`. Arc is coherent (motivate → demo → exercise). Weakness: nearly all content lives in styled markdown HTML — no executable Jupyter cells, so students in the book can't run anything.

| # | Cell | Severity | Finding | Proposed fix |
|---|------|----------|---------|---------------|
| 1 | 2 | CRITICAL | Front-matter slab (Summary / Key Concepts / Resources) before anything is introduced | Cut to a one-sentence orientation, or delete |
| 2 | 4 | MINOR | Fig numbering: references "Fig 2" before Fig 1 (which appears later at cell 13) | Renumber or drop figure numbers |
| 3 | 5 | IMPORTANT | "Even if `bash` isn't your default…" — macOS defaults to `zsh` since 2019; course has Windows students too | Add one sentence: "On macOS the default is `zsh`; on Windows use Git Bash or WSL" |
| 4 | 6 | MINOR | Clone folder `InPy` is cryptic, never explained | Rename to `shell-lesson` or add a line |
| 5 | 9 | IMPORTANT | Shortcut summary shows `ls` colors (Blue / White / Green*) as if canonical — depends on terminal/theme | "Exact colors depend on your terminal theme; the shapes from `ls -F` are reliable" |
| 6 | 10 | IMPORTANT | Numbering jumps 1️⃣ 2️⃣ 3️⃣ to 5️⃣ 6️⃣ 7️⃣ (missing 4️⃣) | Renumber or drop numbered-emoji headers |
| 7 | 15 | MINOR | Joke `ls ././././.` undercuts the pedagogy | Trim to `ls` vs `ls .` |
| 8 | 16 / 37 | CRITICAL | "Finding the Largest File" exercise appears twice, verbatim | Delete cell 16 — cell 37 is the natural home after `sort -k` is introduced |
| 9 | 21 | MINOR | Off-topic exercise ("name / country / where in 10 years") | Replace with a shell task |
| 10 | 26 | IMPORTANT | "Each character typically takes up one byte" — false under UTF-8 (2–4 bytes) | "For ASCII, one char = one byte; UTF-8 uses 2–4 bytes for non-ASCII — see `wc -c` vs `wc -m`" |
| 11 | 33 | MINOR | `cat all_data \| grep "sound" \| sort \| uniq -c \| wc -l` — useless-use-of-cat | Prefer `grep "sound" all_data \| ...` |
| 12 | 40 | IMPORTANT | `find ... -exec grep {} \;` launches one `grep` per file | Use `-exec ... {} +` for batching, or `-print0 \| xargs -0 grep` for space-safe |
| 13 | all | CRITICAL (pedagogy) | No executable cells — every "command" sits in styled `<div>`; students can't run anything from the book | Convert at least the key examples to ```bash fences or `!cmd` Jupyter cells |
| 14 | all | IMPORTANT | Shell-input conventions inconsistent (`$ cmd`, `cmd`, `<div>` with spans) | Pick one: `$ cmd` for input, bare on next line for output |

### 02-variables.ipynb

**Overall shape.** Names, types, assignment, dynamic typing, coercion, `del`, `dir`/`help`, operators, `input()`. Arc is solid for a lecture 2. Opening is **badly ordered**: cells 2–5 present a transition bridge, practice-exercise block, and full solutions **before** variables have been introduced.

| # | Cell | Severity | Finding | Proposed fix |
|---|------|----------|---------|---------------|
| 15 | 2–5 | CRITICAL | Exercises + full solutions appear before any lecture content | Move cells 2–5 to the end of the lecture |
| 16 | 9 | IMPORTANT | "Python uses object references rather than traditional variables" promised but never demonstrated | Add a worked example: `a = [1,2]; b = a; b.append(3); print(a)` |
| 17 | 10 | IMPORTANT | "Dynamic typing + GC provides optimized performance" — misleading | "Provides flexibility, at the cost of some runtime overhead vs static typing" |
| 18 | 28 | IMPORTANT | "Python's 33 reserved keywords" — hardcoded, wrong for 3.13 (35) | Drop the count or compute from `len(keyword.kwlist)` |
| 19 | 28 | CRITICAL | "Identifiers can start with `_`, letter, or `$`" — Python identifiers **cannot** start with `$` | Strike `$` |
| 20 | 32 vs 121 | MINOR | Naming convention term inconsistent: `UpperCamelCase` vs `PascalCase` | Pick one, PEP 8 says `CapWords` |
| 21 | 34 | IMPORTANT | "`del x` deletes the object" — it deletes the **name binding**; object is GC'd only if refcount hits zero | Rewrite accordingly |
| 22 | 37 | MINOR | "real numbers `float`" conflates ℝ with IEEE 754 doubles | "Floating-point numbers `float` (which approximate real numbers)" |
| 23 | 40 | MINOR | Triple quotes section doesn't mention docstring role | Add one line |
| 24 | 59 | IMPORTANT | "Lists are mutable" stated but not demonstrated | Add `fruits[0] = 'mango'; fruits.append('fig')` |
| 25 | 74 | MINOR | `3 == 3.0` is an orphan cell with no frame | Add one-sentence header or delete |
| 26 | 80 | IMPORTANT | "`True` is coerced to `1` in numeric operations" — `bool` **is a subclass of** `int`, not coerced | "`bool` is a subclass of `int`; `True`/`False` are directly usable as `1`/`0`" |
| 27 | 96 | MINOR | `+=` etc. labeled "Increment Addition" | Correct name is "augmented assignment" |
| 28 | 97 | IMPORTANT | `^` labeled "Logical XOR" — it's **bitwise** XOR in Python | "Bitwise XOR (coincides with logical XOR for booleans)" |
| 29 | 113 | IMPORTANT | `eval(input(...))` section titled "only as integer" — `eval` evaluates **any** expression, not only integers; also the security warning is late | Rename section; move the warning up; recommend `int(input(...))` or `ast.literal_eval` |

### 10-numpy-1.ipynb

**Overall shape.** NumPy fundamentals: motivation, creation, attributes, indexing, reshape, fancy / boolean masks, elementwise math, vectorization, broadcasting. Executable code cells throughout. Weaknesses: dated API habits and a filler meta-cell that explains trivial things.

| # | Cell | Severity | Finding | Proposed fix |
|---|------|----------|---------|---------------|
| 30 | 2 | IMPORTANT | TOC + transition bridge appear before NumPy is introduced | Reorder: intro → TOC → content |
| 31 | 7 | MINOR | Typos in blockquote: "that provide high-performance" (→ "provides"), "Regressoin" (→ "Regression"), "Alongside Numpy is most suitable" | Copyedit |
| 32 | 7 | MINOR | "Implemented in C and Fortran" — NumPy itself is C + Python; BLAS/LAPACK backends may be Fortran | "In C, with linear-algebra delegated to BLAS/LAPACK" |
| 33 | 15–17 | IMPORTANT | Cell 16 is `?a.shape` (IPython help, doesn't render in book); cell 17 re-explains cell 15 at length | Delete cell 16, shrink cell 17 to a two-line caption |
| 34 | 18 | MINOR | Comment says "Prints '[5, 2, 3]'" — `print(a)` on NumPy array outputs `[5 2 3]` (no commas) | Fix the comment |
| 35 | 21 | IMPORTANT | Uses `np.random.random(...)` — legacy API; modern is `np.random.default_rng()` | Introduce `default_rng` at least once |
| 36 | 23 | MINOR | Exercise about `np.empty` doesn't tell students the point (uninitialized memory) | Add hint |
| 37 | 41 | MINOR | "Tyr a few examples" typo | "Try" |
| 38 | 51 | IMPORTANT | `mask = (range_arr > 5) * (range_arr < 7.5)` — using `*` for logical AND is non-idiomatic | Use `&` with explicit parentheses |
| 39 | 58 | IMPORTANT | Matrix multiplication uses `.dot()` and `np.dot()`; `@` operator is standard since Python 3.5 | Introduce `@` as primary; keep `.dot` for recognition |
| 40 | 64–67 | IMPORTANT | `np.vectorize` story misses the caveat: **it's not actually vectorized** — just a Python loop in a convenience function | Add one sentence: "`np.vectorize` is a convenience, not a performance boost" |
| 41 | 68 | MINOR | "OTHO" typo | "OTOH" |
| 42 | 69 | MINOR | `1 * (x >= 0)` works but obscures intent; Heaviside convention at `x=0` unspecified | Use `.astype(int)` and name the convention |
| 43 | 82 | IMPORTANT | One mega-cell shows outer product + row-add + col-add + scalar mult — four ideas in one wall | Split into four short cells |
| 44 | 85 | MINOR | Broadcasting rules listed as text but no visual | Add small ASCII sketch or link to canonical NumPy broadcasting diagram |

### 15-pandas.ipynb

**Overall shape.** The most modern and tightest of the four. Series → DataFrame → IO → select/filter → transform → groupby → missing data → merge → mini-project → exercises. Uses f-strings and idiomatic pandas 2.x. Includes a forward-looking PyArrow callout.

| # | Cell | Severity | Finding | Proposed fix |
|---|------|----------|---------|---------------|
| 45 | 3 | MINOR | Empty section / orphan "Back to TOC" link | Delete the empty cell |
| 46 | 8 | MINOR | `name="Temperature (°C)"` + `f"{...:.1f}°C"` — `°` glyph may render oddly in some PDF exports | Optional: fall back to `"deg C"` |
| 47 | 12 | MINOR | Sample names (Alice/Bob/Charlie) don't match the course's Dakar/Abidjan/Lagos framing | Optional: use Aïcha / Boubacar / Khadija for continuity |
| 48 | 18 | CRITICAL | Nested `<a>` tags with "Lecture 1" inner text and "0</a>" outside — corrupt markup, probably meant "Lecture 10" | Replace with `<a href="10-numpy-1.html">Lecture 10</a>` |
| 49 | 21 | MINOR | No mention of `.query()` as a cleaner multi-condition alternative | Add one sentence |
| 50 | 23 | MINOR | `.apply(lambda x: "A" if ... else ...)` for grading — `pd.cut` is shown later as the vectorized form | Add a note that `pd.cut` is the idiomatic form (already shown at cell 36) |
| 51 | 28 | MINOR | `.agg({"Name": "count", ...})` — named aggregation `.agg(count=("Name","count"), ...)` is the modern idiom | Show named aggregation once |
| 52 | 31 | IMPORTANT | Four missing-data strategies shown; `.interpolate()` is **asked for in Exercise 4** but never introduced | Add `.interpolate()` as strategy 5 |
| 53 | 31 | MINOR | Forward-fill shown without the time-series bias warning | Add one-line caveat |
| 54 | 38 vs 44 | MINOR | Exercise asks for total spending per customer; solution uses inner `pd.merge` — would miss zero-order customers | Note the assumption, or switch to left merge |
| 55 | 46 | CRITICAL | Exercise 4 has an empty `<details>` block — no solution shown | Provide a solution or state "Solution left as an exercise" |
| 56 | 48 | MINOR | PyArrow callout misses the "`pip install pyarrow`" prerequisite | Add one line |

**Good signs in all four lectures.** The author's voice is strong, the real-world framing (hearing-test data, climate/Dakar data, satellite imagery) is specific and motivating, and the pandas lecture in particular is modern and idiomatic. Where the issues cluster is: (a) the leftover HTML scaffolding from the legacy site that creates ordering issues and empty blocks, (b) a few factual slips that an instructor would catch on a close read, and (c) some dated API habits (`np.random.random`, `.dot`, `*` for masks) that are harmless but worth updating given the pinned environment.

---

## Severity rollup across the 4 lectures

- **CRITICAL** findings: 6 (2 content errors, 2 broken markup, 2 duplicate/missing content)
- **IMPORTANT** findings: 20 (mostly factual slips + ordering)
- **MINOR** findings: 30 (typos, style, phrasing)

## What this PR applies directly (clear factual fixes, no judgment call)

See the per-fix commit — 11 MINOR / IMPORTANT factual corrections:

1. 02-variables: remove `$` as valid identifier start (CRITICAL factual)
2. 02-variables: "Python's 33 keywords" → compute from `keyword.kwlist`
3. 02-variables: `^` labeled "bitwise XOR" (was "logical XOR")
4. 02-variables: `del x` wording — removes the name binding, not the object
5. 02-variables: `bool is a subclass of int` (was "coerced to")
6. 00-shell: "each character one byte" → add UTF-8 caveat
7. 10-numpy-1: fix typos (Regressoin, Tyr, OTHO)
8. 10-numpy-1: fix `print(a)` comment showing `[5, 2, 3]` → `[5 2 3]`
9. 10-numpy-1: `*` for masks → `&`
10. 10-numpy-1: add note that `np.vectorize` is not actually vectorized
11. 15-pandas: fix the corrupt nested `<a>` tag

## What this PR flags for approval (content edits beyond MINOR)

The remaining 20+ findings require editorial judgment or multi-cell content changes:

- **00-shell reorganization**: the whole lecture needs converted-to-executable-cells or at least fenced-bash discipline (CRITICAL pedagogy).
- **00-shell**: the duplicated "Find Largest File" exercise (delete one) and the off-topic "name/country/10 years" exercise.
- **02-variables ordering**: cells 2–5 (exercises + solutions) need to move to the end.
- **10-numpy-1**: filler cells 15–17 need shrinking, mega-cell 82 needs splitting.
- **15-pandas**: Exercise 4's missing solution.
- **All lectures**: 25+ more MINOR edits listed in the per-cell tables above.

Needs the author's call on whether to go sentence-by-sentence or to triage.

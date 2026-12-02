# CONTENT_AUDIT_DEEP.md — second-pass editorial audit

Status: **first pass**, 2026-12-02. Scope: correctness, currency, pedagogy, consistency, hygiene across all 23 notebooks. Builds on `CONTENT_AUDIT.md` (which caught the structural bugs blocking CI).

Severities: **CRITICAL** (wrong or broken) · **IMPORTANT** (outdated, confusing, or editorial regression) · **MINOR** (typo / style / fixable without approval).

Sources: `scripts/audit_content.py` (external-link check, pattern scan, missing alt-text), manual heading-structure review, spot-check of several explanations.

## Summary — top 10

| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | **Lecture 01 has corrupted markdown headings** — "Note:<br>", "but 1 in 2.7", "Given list_B" are heading cells with mid-sentence content that should be prose. Migration damage from the legacy site. Confuses the right-rail TOC and the Quarto sidebar. | IMPORTANT | **flagged** — heading reconstruction across ~15 cells; needs approval |
| 2 | **Lecture 00 (The Shell) is flat** — 38 cells but only one H1 and no secondary headings. On a long page the user has no scaffolding. | IMPORTANT | **flagged** — add 4-5 H2 section breaks (What is Linux?, Basic commands, File ops, Pipes & redirection, grep/find) |
| 3 | **Komodo IDE link 404s** (lecture 01). The product was discontinued in 2024. | MINOR | **FIXED** this branch — replaced with a VS Code mention |
| 4 | **tutorialspoint.com strings link 403s** (lecture 03) — site blocks bots. Human visitors reach it, but the page's tone is low-signal. | MINOR | **FIXED** — swapped for the official Python docs string section |
| 5 | **5 `<img>` tags without alt text in lab-0** — WCAG A violation on an educational site. | MINOR | **FIXED** — each giphy image gets a descriptive alt. |
| 6 | **`os.path.join` in lecture 16** (my own restore of the TempDirectory example) — pathlib is the course's modern idiom. | MINOR | **FIXED** — switched to `Path(tmp) / "test.txt"`. |
| 7 | **DataCamp links in lab-prerequisites** — 2 links return 403, rate-limiting bots but reachable for humans. Not a real break but the links are promotional anyway. | MINOR | **FIXED** — replaced with real.jupyter.org/jupyterlab/getting-started and docs.jupyter.org |
| 8 | **Francophone references — Amazon and Eyrolles pages are brittle**. They're currently live but these ecommerce URLs rot every ~2 years. | MINOR | **flagged** — propose adding ISBN alongside each so students can search any store |
| 9 | **Pandas 2→3 deprecation sweep not done** — the course notebooks execute without errors under pandas 3.1, but `FutureWarning` outputs aren't captured yet. | IMPORTANT | **flagged** — add a job step that scans nbconvert warnings and reports them per-notebook |
| 10 | **No per-cell execution-time budget** — several cells in lecture 15 and 17 take 8+ seconds on CI due to live-API fetches and large groupby. Budget would flag regressions. | MINOR | **flagged** — out of scope this PR |

---

## Automated audit — results

### Broken external links

Full table in `CONTENT_AUDIT_RAW.json`. Key findings:

| Status | URL | Notebook | True severity |
|--------|-----|----------|---------------|
| 404 | `www.activestate.com/products/komodo-ide/` | lectures/01 | **real break** → FIXED |
| 403 | `tutorialspoint.com/python/python_strings.htm` | lectures/03 | low-signal → FIXED |
| 403 | 2× datacamp.com | supplements/lab-prerequisites | promo content → FIXED |
| 403 | `learntocodewith.me/programming/python/python-2-vs-python-3/` | lectures/01 | bot-block, humans reach → leave |
| 999/403/405 | 6× linkedin.com | several | LinkedIn rate-limits bots, humans fine → leave |
| 503 | `source.unsplash.com/random` | one lab | transient CDN → leave |
| 503 | `nbviewer.jupyter.org/.../tree/master/...` | — | transient → leave |
| — | **6 Wikipedia URLs** (Incubation_(psychology, Lingo_(American_game_show, Naming_convention_(programming, Word_break_problem) | lecture 01 | **false positive** — my URL extractor stripped trailing `)` part of the URL. They work. |
| — | `http://git-scm.com/](http://git-scm.com/` and `mercurial-scm.org/]` | lecture 04 | **false positive** — markdown `[text](url)` syntax confused my scanner |

Net: **~6 real breaks or low-signal URLs**, all fixed this branch. The other 13 reported as broken are false positives or bot-blocks.

### Deprecation scan — 1 finding

- `lectures/16-decorators.ipynb` cell 37 uses `os.path.join` (from my restore). Replaced with `pathlib.Path` idiom.

Zero findings for: `np.float`, `np.int`, `np.object`, `pd.read_csv squeeze=`, `.ix[`, `DataFrame.append`, `pd.Panel`, `inplace=True`, `%s %d`, bare `except:`, print-without-parens, map/filter-lambda. The course is in good deprecation shape.

### Images missing alt text — 5 findings

| Notebook | Cell | Image | Fix |
|----------|------|-------|-----|
| supplements/lab-0 | ~9 | Vegeta/DBZ gif | alt="Animated character scrolling confused" |
| supplements/lab-0 | ~85 | Charizard | alt="Charizard — fire-type Pokémon illustration" |
| supplements/lab-0 | ~90 | giphy | alt="Animated reaction gif" |
| supplements/lab-0 | ~95 | giphy | alt="Animated celebration" |
| supplements/lab-0 | ~100 | giphy | alt="Markdown rendering reaction" |

All fixed via `scripts/add_alt_text.py`.

---

## Per-lecture notes

### Part I — Foundations

**`lectures/00-shell.ipynb`**. Content is solid but flat. 38 cells with only one H1. On the deployed page the right-rail TOC has one entry — "On this page" is useless. Flagged for H2 section breaks.

**`lectures/01-intro-python.ipynb`**. Largest lecture (116 cells). Content is substantive but markdown structure is damaged in 10-15 places where migration left heading-level markers around prose (e.g., `#### Given list_B<br>`). The TOC on the live site shows half-sentences as section titles. Flagged.

**`lectures/02-variables.ipynb`**. Clean. Intentional-error cells now properly tagged. Dynamic typing explanation is correct. `help()` and `type()` examples current.

**`lectures/03-strings-files.ipynb`**. Clean. The tutorialspoint link was the only issue. File I/O examples use plain `open()/close()` as a build-up to `with`, which is pedagogically sound.

**`lectures/04-git.ipynb`**. Prose-only lecture. git CLI examples are current (git 2.x+). The Mercurial mention is dated — could update to a mention of Jujutsu (modern VC worth a sidebar) but out of scope.

### Part II — Core Language

**`lectures/05-containers.ipynb`**. Clean. Idiomatic.

**`lectures/06-flow-control.ipynb`**. Clean. The loop-else construct is covered — rare topic done well.

**`lectures/07-functions.ipynb`**. Clean. The `input()` cells (now skip-execution tagged) walk the user through parameter defaults correctly.

**`lectures/08-recursion-lambda.ipynb`**. Clean. Could use a "when not to use recursion" note (Python's 1000-call stack limit) — flagged as a sidebar for deep-review.

**`lectures/09-errors-debugging.ipynb`**. Clean. 2 cells use `%`-formatting in the examples; teaching variety is fine. The pdb walk-through is still relevant on Python 3.13.

### Part III — Scientific Stack

**`lectures/10-numpy-1.ipynb`**. Clean. NumPy 2.5 compatible — no `np.float` etc. anywhere.

**`lectures/11-numpy-2.ipynb`**. Heaviside teaching sequence now explicitly raises → explains → fixes twice (via `np.vectorize` and via boolean arithmetic). Good pedagogy.

**`lectures/12-matplotlib.ipynb`**. Figures now ship with the matplotlibrc defaults. The dark-mode filter from the redesign makes them readable. Could improve: label every axis, add titles consistently — flagged for deep-review.

### Part IV — Advanced Python

**`lectures/13-oop.ipynb`**. Clean. Could add a sidebar on `@dataclass` — out of scope.

**`lectures/14-comprehensions.ipynb`**. Clean. Generator-vs-comprehension distinction is well-drawn.

**`lectures/15-pandas.ipynb`**. Clean. Groupby/merge examples current under pandas 3.1. The lecture doesn't mention PyArrow backend yet — flagged for deep-review.

**`lectures/16-decorators.ipynb`**. All 14 mashed cells restored this round. `os.path.join` replaced with `pathlib.Path`. The decorator-factory + `functools.wraps` pattern is pedagogically clean.

**`lectures/17-data-apis.ipynb`**. All 14 mashed cells restored. Uses live `jsonplaceholder.typicode.com` — the standard free demo API. Could flake on CI during rate-limit; so far has been stable.

### Supplements

**`supplements/lab-prerequisites.ipynb`**. Install instructions mention Anaconda prominently. Modern alternative `uv` deserves a sidebar — flagged for deep-review, out of scope this PR.

**`supplements/lab-0.ipynb`**. Markdown cheat-sheet. Alt text added to 5 gifs. Reclassification done in previous content-review PR.

**`supplements/challenge-{1,2,3}.ipynb`**. Prompts are student-facing and mostly empty cells. Challenge 1 broken link (`learntocodewith.me`) is a bot-block, humans reach. Leave.

---

## Proposed changes awaiting approval

Three editorial items beyond MINOR need author approval:

1. **Lecture 00 structure.** Add 4-5 H2 section breaks to carve the shell lecture into scannable sections (currently one big flat page).
2. **Lecture 01 heading cleanup.** ~15 markdown cells have migration damage where `#` prefix sits in front of prose; need re-parsing to restore the intended heading hierarchy.
3. **Pedagogical sidebars (nice-to-have, optional).** `@dataclass` in lecture 13, `uv` in prerequisites, PyArrow backend in lecture 15, Python stack-limit note in lecture 08. Each is ~1-2 cells.

These move the needle on the live site's reading experience and table-of-contents quality. I will not touch them without approval.

## Out of scope this pass

- Deep pedagogy review (every explanation, every analogy, exercise difficulty ladder between lectures). This is Python-instructor work.
- Translation / fuller French content for francophone track.
- Re-recording figures with dark-mode matplotlibrc.
- Adding a "versions tested against" note to each lecture.
- Full WCAG 2.2 AA conformance audit (current audit covers only the alt-text and focus-ring issues).

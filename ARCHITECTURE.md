# Architecture — `python-for-science`

This document is the single reference for how the site is built. It covers the content pipeline, the custom theme, the client-side JS, the design system, the custom pages, the progress tracker, the scripts, the CI, and the gotchas we've already paid for in time.

Audience: whoever edits this repo next — collaborator, future self, or an LLM.

---

## 1. Overview

- **Format.** [Quarto](https://quarto.org) book, output to `_book/`, published to **`gh-pages`** branch, served at **<https://airina-labs.github.io/python-for-science/>**.
- **Content.** 18 Jupyter notebook lectures (`lectures/00-shell.ipynb` … `lectures/17-data-apis.ipynb`) + 6 supplements (`supplements/`). Three editorial `.qmd` pages (`index.qmd`, `map.qmd`, `curriculum.qmd`) + a styled `404.qmd`.
- **Execution model.** `execute.enabled: false` + `freeze: true` in `_quarto.yml`. Quarto does **not** re-execute on render — notebook outputs come from whatever is stored in the `.ipynb` files. Refresh via `.github/workflows/execute-notebooks.yml` (manual dispatch).
- **Theme.** Custom SCSS layered on Bootstrap `cosmo` (light) / `darkly` (dark). ~700 lines of vanilla JS in `assets/site-include.html` (progressive enhancement; the site degrades gracefully with JS off).
- **GitHub identity.** Repo under `AIRINA-Labs`. SSH remote alias `github-airina-labs`. Commits authored as `ai-technipreneurs`. Umbrella rule: **no Claude / Anthropic attribution** anywhere (no `Co-Authored-By` trailer, no footer, no `CITATION.cff` entry).

---

## 2. Repo layout

```
python-for-science/
├── _quarto.yml                    # book config, chapters, SCSS theme stack
├── index.qmd                      # landing
├── map.qmd                        # Course Map dashboard
├── curriculum.qmd                 # full curriculum list
├── 404.qmd                        # styled not-found page
├── requirements.txt               # Python deps for execute workflow
├── references.bib                 # BibTeX (currently empty)
│
├── lectures/                      # 18 .ipynb
├── supplements/                   # 6 .ipynb (lab-prereq, lab-0, challenge-1/2/3, algorithms-bonus)
│
├── _sass/                         # 13 SCSS modules — see §4
├── assets/
│   ├── site-include.html          # ~700 lines of vanilla JS — see §5
│   ├── og-template.html           # 1200×630 HTML template for OG cards
│   ├── hero.svg                   # legacy; hero now uses a Lorenz canvas
│   ├── favicon.svg
│   ├── icons/                     # 8 duotone SVGs + python.svg logo
│   └── og/                        # 19 pre-generated OG preview PNGs
│
├── scripts/                       # ~50 idempotent Python/JS one-shots — see §9
├── _filters/                      # Lua filter(s) for Quarto
├── .github/workflows/             # publish.yml + execute-notebooks.yml
├── audit-reports/                 # local-only Playwright shots + Lighthouse (gitignored)
└── ARCHITECTURE.md                # this file
```

---

## 3. Content pipeline

```
author edits .ipynb / .qmd / _sass/*.scss / site-include.html
    │
    ▼
(optional) scripts/*.py mutate notebooks via sentinel pattern
    │
    ▼
git push origin main
    │
    ▼
.github/workflows/publish.yml   ← renders Quarto, outputs _book/
    │
    ▼
pushes _book/ to gh-pages branch
    │
    ▼
.github/workflows/pages build and deployment   ← GitHub Pages picks it up
    │
    ▼
serves at airina-labs.github.io/python-for-science/
```

- Full round-trip ~90–180 s.
- To re-execute notebooks (refresh outputs embedded in `.ipynb`): trigger `execute-notebooks.yml` manually (`gh workflow run execute-notebooks.yml`). Uses `scripts/run_all_notebooks.py`, 180 s per-cell timeout, 600 s per notebook.

---

## 4. Theme stack

`_quarto.yml` loads SCSS modules in this order (both light and dark). **Order matters** — later modules override earlier ones.

| # | File | What's in it |
|---|---|---|
| 0 | `darkly` / `cosmo` | Bootstrap base |
| 1 | `_tokens.scss` | All CSS custom properties: spacing, type scale (fluid clamps), radii, shadows, motion durations, two color palettes (dark / light), per-part accent overrides, banner tints |
| 2 | `_base.scss` | Element-level typography, reading-progress bar, skip link, navbar backdrop-blur, scroll-reveal initial state, link focus ring |
| 3 | `_topbar.scss` | Nav chrome |
| 4 | `_sidebar.scss` | Sidebar rebuild: header, mono-caps part labels, `.lec-num` grid, `.nav-glyph` grid for top-level entries, hover/active states, `.progress-completed` markers, search chrome with `⌕`/`⌘K` |
| 5 | `_toc.scss` | Right-rail table of contents |
| 6 | `_code.scss` | Terminal-chrome code blocks (traffic lights, language pill top-left, copy button top-right), DataFrame tables, Matplotlib figure invert-filter for dark mode |
| 7 | `_banners.scss` | 14 callout types, `.executed-badge` (reproducibility pill), `.learn-block` + `.learn-time` time chip |
| 8 | `_landing.scss` | Hero (aurora + numeral + cascade + Lorenz canvas), `.landing-intro`, `.hero-subtitle`, `.lecture-intro`, Start Here grid, curriculum rows, Resources, Credits, `.cite-block`, `.fourohfour` |
| 9 | `_paths.scss` | Learning Paths 2×2 tiles, per-tile `--_pa` accent, `<details>` expansion to full-row |
| 10 | `_command-palette.scss` | ⌘K modal styling |
| 11 | `_progress.scss` | Local progress tracker UI: Continue banner, lecture Mark-complete button, sidebar + curriculum ✓ markers, Reset link |
| 12 | `_course-map.scss` | Course Map page: overall gradient bar, per-part cards, state styles |
| 13 | `_mobile.scss` | Touch-target floor (44px), bottom-sheet sidebar on narrow, reduced-motion safety net, forced-colors fallback |

**Palette & per-part theming** live entirely in `_tokens.scss`. The rest of the system references `var(--accent)` etc. — override the variable and every treatment re-tints.

---

## 5. Client-side JS (`assets/site-include.html`)

One `<script>` block, IIFE-wrapped, ~700 lines. Each module wrapped in `try/catch` inside `init()` so one failure doesn't take down the whole page. Called at `DOMContentLoaded`.

| # | Function | What it does |
|---|---|---|
| 1 | `setPartTheme()` | Reads `/lectures/NN-` from `location.pathname`, adds `body.part-foundations|core|scistack|advanced|supplements` so SCSS per-part overrides kick in |
| 2 | `enhanceSidebar()` | Auto-expands every `.sidebar-item-section` (no hidden lectures). For each `.sidebar-link` matching `/lectures/NN-`: strips `Lecture N — ` prefix, prepends `<span class="lec-num">NN</span>`. Tags each `.sidebar-item-section` with `.part-*` from its `.menu-text`. Injects `.nav-glyph` for Home / Course map / Full curriculum |
| 3 | `initProgress()` | Top-of-page reading-progress bar. Hides itself when `main.content` fits viewport |
| 4 | `initTocHighlight()` | Right-rail TOC active state via `IntersectionObserver` (`rootMargin: '0px 0px -60% 0px'`). Marks first heading active on load |
| 5 | `initCommandPalette()` | ⌘K / Ctrl+K / `/` modal. Static `COURSE_INDEX` array with `num`, `title`, `slug`, `kw`, `time`, `part`, optional `group` + `hash`. Fuzzy-ranked scoring, keyboard nav, `aria-activedescendant` not yet set |
| 6 | `openPathFromHash()` | If URL has `#path-sci` / `#path-cs` etc., opens the matching `<details class="path-tile">` and scrolls |
| 7 | `initRevealOnScroll()` | `IntersectionObserver` adds `.in-view` to selected elements (`.cell, .banner, .learn-block, .howto-card, .start-card, .path-tile, .chip-part, .cred-card, main.content > section, main.content > h2, main.content > h3`). SCSS fades from `opacity: 0 + translateY(10px)` → visible |
| 8 | `initLectureProgress()` | Local progress tracker — see §8 |
| 9 | `initHeroAttractor()` | Lorenz attractor canvas animation in the hero. σ=10, ρ=28, β=8/3, dt=0.006, 10 steps/frame, 500-step warm-up, 2% per-frame fade for trails, color cycles gold → blue → violet. Static snapshot under `prefers-reduced-motion` |
| 10 | `insertLearnTime()` | Pulls `entry.time` from `COURSE_INDEX`, appends `<span class="learn-time">⏱ ~N min</span>` into `.learn-block .learn-heading` |
| 11 | `initCiteCopy()` | Copy button for the landing's BibTeX block. `navigator.clipboard.writeText`, 1.8 s "Copied ✓" feedback |

### `COURSE_INDEX` schema

Single source of truth for ⌘K + the time chip + the Continue banner:

```js
{ num:'10', part:'Scientific Stack', title:'NumPy, Part 1',
  slug:'10-numpy-1', kw:'numpy array ndarray shape dtype …',
  time:75, group: /* optional: 'root', 'supplements' */ }
```

When you add a lecture or supplement, update `COURSE_INDEX` in `site-include.html`, or ⌘K won't find it and the time chip won't render.

---

## 6. Design system

See also `~/.claude/projects/.../memory/reference_fancy_design_system.md` for the deeper reference.

### 6.1 Typography

| Role | Face | Loaded via |
|---|---|---|
| Display (H1 / H2 / H3, hero title, deck subtitle) | **Fraunces** variable (axes: `opsz`, `SOFT`, `WONK` tuned per role) | Google Fonts preconnect + preload + stylesheet in `_quarto.yml` `include-in-header` |
| Body | **Inter** 300–800 | same |
| Code + mono UI (sidebar, callout pills, chips, numerals) | **JetBrains Mono** 400/500/600 | same |
| Legacy fallback | **Instrument Serif** | kept in font-family lists |

### 6.2 Palette

Dark-mode defaults loaded first; light mode is a `data-bs-theme="light"` override. Full set in `_sass/_tokens.scss`.

| Token | Dark | Light | Where it's used |
|---|---|---|---|
| `--bg` | `#050816` | `#fefdf8` | page background |
| `--bg-elev` | `#0b1120` | `#ffffff` | cards |
| `--bg-sub` | `#141a2c` | `#f6f3e8` | sidebar bg |
| `--bg-code` | `#030712` | `#0f172a` | code block bg |
| `--ink` | `#eef1f8` | `#0f172a` | prose |
| `--ink-2` | `#b6bed1` | `#334155` | secondary prose |
| `--ink-mute` | `#8794ad` | `#475569` | labels, captions |
| `--accent` | `#ffd43b` Python yellow | `#92400e` burnt orange | default accent (Foundations part) |

### 6.3 Per-part theming

`body.part-*` sets `--accent`, `--accent-2`, `--accent-soft`, `--accent-glow`. The rest of the CSS references `var(--accent)` — everything re-tints automatically (code stripe, callout, sidebar active row, margin numeral, path tile).

| Part | URL match | Dark accent | Light accent |
|---|---|---|---|
| Foundations | `/lectures/00–04-` | `#fde047` | `#92400e` (default) |
| Core | `/lectures/05–09-` | `#93c5fd` | `#1d4ed8` |
| Scientific Stack | `/lectures/10–12-` | `#34d399` | `#047857` |
| Advanced | `/lectures/13–17-` | `#c4b5fd` | `#6d28d9` |
| Supplements | `/supplements/` | `--ink-mute` | `--ink-mute` |

### 6.4 Icons

8 duotone SVGs in `assets/icons/`, loaded via `background-image` (not CSS `mask-image` — that would flatten to one color).

| Icon | Color | Used in |
|---|---|---|
| `book.svg` | gold | Start Here / Read online |
| `cloud-up.svg` | gold | Start Here / Run on Colab |
| `monitor.svg` | gold | Start Here / Run locally |
| `github.svg` | gold | Start Here / On GitHub |
| `flask.svg` | gold | Learning Path / Scientific computing |
| `code.svg` | Python blue | Learning Path / For CS |
| `cpu.svg` | emerald | Learning Path / Data & ML |
| `sigma.svg` | violet | Learning Path / Numerics & Math |

Each SVG has a `.primary` stroke in its accent and a `.secondary` fill wash (`fill-opacity` 0.14–0.28) for depth.

**Pandoc gotcha**: SVGs are externalized; inline SVG in `.qmd` would have `viewBox` lowercased by Pandoc, breaking rendering. See §12.

### 6.5 Callouts

14 types in `_banners.scss`, all share: unified `background: linear-gradient(135deg, color-mix(accent 10%, bg-elev) …)`, 3 px left stripe in `--_cue`, top-right emoji+label pill `::after` with `content: var(--_label)`.

| Class | Emoji | Label | Cue token |
|---|---|---|---|
| `.banner-insight` | 💡 | INSIGHT | `--edge-concepts` (blue) |
| `.banner-example` | 🧪 | EXAMPLE | `--edge-takeaway` (gold) |
| `.banner-pitfall` | ⚠ | PITFALL | `--edge-practice` (rose) |
| `.banner-takeaway` | ✅ | TAKEAWAY | `--edge-summary` (emerald) |
| `.banner-thread` / `.banner-bridge` | 🧵 | THREAD | `--accent` (per-part) |
| `.banner-reference` | 📚 | REFERENCE | `--edge-resources` (violet) |
| `.banner-objective` | 🎯 | OBJECTIVE | amber |
| `.banner-summary` | ✅ | SUMMARY | emerald |
| `.banner-resources` | 📚 | RESOURCES | violet |
| `.banner-concepts` | 💡 | CONCEPTS | blue |
| `.banner-real` | 🌍 | REAL WORLD | orange |
| `.banner-practice` | 💪 | PRACTICE | rose |
| `.banner-exercise` | 📝 | EXERCISE | violet-rose |
| `.banner-end` | — | — | gradient, unified pill hidden |

**Mobile fix**: under `max-width: 480 px` the label pill is `display: none` (would collide with the heading); the heading emoji already carries the semantic cue. `.banner-heading` reserves `padding-right: 120 px` at wider widths so long headings wrap before the pill.

### 6.6 Hero

Hero composition, stacking from back to front inside `.hero`:

1. `.hero::before` aurora radial-gradient, 24 s shift animation
2. `.hero::after` dot-grid overlay
3. `.hero-cascade` (currently masked behind the canvas) — 18 lecture titles scrolling vertically, 48 s loop
4. `.hero-attractor` — Lorenz canvas, 5:3 aspect ratio, dark-navy bg, `z-index: 1`
5. `.hero-copy` (left column): eyebrow pill + duotone H2 title + Fraunces italic deck subtitle + CTA row
6. `.hero-numeral` — giant italic "18" in the top-right (hidden under 880 px)
7. Python logo in the eyebrow pill

Title uses `.accent` (gold) on "scientific computing" and `.accent-2` (Python blue) on "data science".

### 6.7 Landing structure

`index.qmd` renders, top to bottom:

- Hero
- `## Welcome` with `.landing-intro` drop-cap prose
- `## Start here` with 3-card `.howto-grid`
- `## Learning paths` with 2×2 `.path-tiles`
- `## The 18 lectures` compressed chip grid
- `## Resources` with Francophone + Anglophone columns
- `## Credits` with author + technical-support cards
- Contribute footer
- `## Cite this course` with `.cite-block` (human citation + BibTeX + Copy button)

---

## 7. Custom pages

| Path | Source | Purpose |
|---|---|---|
| `/` | `index.qmd` | Landing |
| `/map.html` | `map.qmd` | Course Map — overall + per-part progress bars, 24 state-aware cards |
| `/curriculum.html` | `curriculum.qmd` | Full curriculum, grouped per part, with per-lecture summaries |
| `/404.html` | `404.qmd` | Styled not-found with three CTAs (Course map, Full curriculum, Lecture 00) |
| `/lectures/NN-name.html` | `lectures/NN-name.ipynb` | Individual lectures |
| `/supplements/*.html` | `supplements/*.ipynb` | Labs + challenges + algorithms-bonus |

Sidebar nav (set in `_quarto.yml` `book.chapters`):

```yaml
chapters:
  - text: "Home"
    file: index.qmd
  - text: "Course map"
    file: map.qmd
  - text: "Full curriculum"
    file: curriculum.qmd
  - part: "Foundations"
    chapters:
      - lectures/00-shell.ipynb
      - …
```

---

## 8. Progress tracker

Browser-local, no backend, nothing sent anywhere.

**Store**: `localStorage['pypro-progress']`

**Shape**:

```json
{
  "lectures": {
    "10-numpy-1": { "state": "completed", "at": 1733562000000 },
    "11-numpy-2": { "state": "visited",   "at": 1733562600000 }
  },
  "lastVisited": "11-numpy-2"
}
```

- `state` ∈ {`"visited"`, `"completed"`}
- `visited` is auto-applied on page load (only if not already `completed`)
- `completed` requires explicit click on the Mark-complete button
- `lastVisited` always = the most recently touched slug (any state)

**Surfaces**:

| Surface | Reads | Writes |
|---|---|---|
| Mark-complete button at bottom of each lecture | state for current slug | toggles state ↔ |
| Sidebar `.sidebar-link.progress-completed` | state of every lecture | — |
| Curriculum `.lecture-row.progress-completed` | state of every lecture | — |
| Course Map cards + per-part counters + overall bar | state of every lecture | — |
| Landing "Continue where you left off" banner | `lastVisited` (iff `state !== 'completed'`) | — |
| Footer "Reset course progress" link | — | `localStorage.removeItem` + reload |

**Updated by** `initLectureProgress()` on every page load; by button clicks; by reset link.

---

## 9. Scripts

All notebook-mutating scripts are **idempotent via a sentinel** embedded in the cell(s) they change. Re-running a script after a `git revert` or on partially-mutated notebooks is safe.

### 9.1 Content-mutating

| Script | Sentinel | Purpose |
|---|---|---|
| `add_executed_badge.py` | `executed-badge-v1` | Inserts `.executed-badge` pill after the first H1 cell |
| `add_lecture_intros.py` | `lecture-intro-v1` | Italic `.lecture-intro` paragraph between H1 and `.learn-block` |
| `add_seo_descriptions.py` | `pypro-description-v1` | Per-lecture `description:` in YAML frontmatter |
| `inject_og_image.py` | `og-image-v1` | Per-lecture `image: ../assets/og/lec-NN.png` in YAML |
| `add_sidebars.py` | — | Legacy sidebar-structuring |
| `add_code_docs.py` / `audit_code_docs.py` | — | Docstring tooling across code cells |
| `add_fig_alt.py` | — | Alt text for figure outputs |
| `apply_editorial_fixes.py` + `_batch2.py` + `editorial_batch1…5.py` + `editorial_final_pass.py` + `apply_minor_fixes.py` + `apply_structural_fixes.py` | `batch<N>:<key>-v1` | Historical editorial batches (bridges, L10↔L11 dedup, L01 re-scope, C3 rebuild, C1/C2 re-tier) — kept for traceability |

### 9.2 Structural / clean-up

| Script | Purpose |
|---|---|
| `sanitize_notebooks.py` | Normalize nbformat, trim chrome |
| `trim_notebook_chrome.py` | Strip Colab/VSCode metadata |
| `fix_bash_cells.py` | Convert `!git`/`!curl` demo cells → ```bash fences (they'd hang CI otherwise) |
| `convert_shell_divs_to_bash.py` | Same idea, for raw-HTML shell demos |
| `remove_banner_end.py` | One-shot removal of legacy `.banner-end` footers |
| `fix_leading_triple_dash.py` | YAML fence hygiene |
| `restore_mashed_cells.py` / `unmash_v2.py` | Recover from cell-concat accidents |
| `strip_heading_numbers.py` + `strip_toc_link_numbers.py` + `dedupe_toc_numbering.py` | TOC numbering hygiene |
| `sentence_case_headings.py` | Lower-case non-leading heading words |
| `fix_banner_heading_semantics.py` + `fix_learn_heading_semantics.py` | Ensure `.banner-heading` and `.learn-heading` use semantic markup |
| `refine_toc_and_learn.py` | Restyle learn-block + inline TOC |
| `restructure_lecture_00.py` + `restructure_03_and_11.py` + `reorder_challenge_2.py` + `fix_lecture_01_headings.py` + `reclassify_lab0.py` | One-shot content restructures |
| `fill_exercise_solutions.py` | Insert solution cells for exercise blocks |
| `tag_notebook_cells.py` + `tag_raising_from_outputs.py` | Metadata tags for execution behavior |
| `strip_pandas_version_warnings.py` | Clean output cells of noisy deprecation warnings |

### 9.3 Audit / review

| Script | Purpose |
|---|---|
| `audit_content.py` | Per-lecture content report |
| `audit_warnings.py` | Collect execution warnings |
| `deep_audit.py` | Deeper structural audit |
| `dump_for_review.py` | Flatten notebooks to plain text for hand review |

### 9.4 Build / infrastructure

| Script | Purpose |
|---|---|
| `run_all_notebooks.py` | Driver used by the `execute-notebooks.yml` CI workflow |
| `rewrite_old_urls.py` | Migrate old URL references |

### 9.5 OG pipeline

| Script | Purpose |
|---|---|
| `generate_og_images.js` | Playwright renders `assets/og-template.html` 19 times (landing + 18 lectures) at 2× DPR to `assets/og/*.png`. Run with `NODE_PATH=audit-reports/node_modules node scripts/generate_og_images.js` — Playwright lives in `audit-reports/`, not the project root |
| `inject_og_image.py` | Writes per-lecture `image:` into YAML (idempotent, sentinel `og-image-v1`) |

---

## 10. Open Graph pipeline

- `assets/og-template.html` — 1200×630 HTML card, query-string driven (`?kind=…&part=…&num=…&title=…&partLabel=…`). Fraunces italic numeral + title, per-part accent, aurora backdrop. Landing variant drops the numeral and uses a yellow+blue duotone "18".
- Rendered via Playwright at 2× DPR → 2400×1260 raster → saved as `assets/og/{landing,lec-00,…,lec-17}.png`.
- Book-level in `_quarto.yml`: `site-url`, `image: assets/og/landing.png`, `description:`, `twitter-card: card-style: summary_large_image`.
- Per-lecture `image: ../assets/og/lec-NN.png` in each notebook YAML (via `scripts/inject_og_image.py`).
- `index.qmd` + `curriculum.qmd` drop any hand-written `og:*` tags from their `include-in-header` — keeping only fonts, canonical, JSON-LD (see §12).
- JSON-LD `Course` schema on landing only (Google rich snippets).
- `<link rel="canonical">` added manually per page (Quarto doesn't auto-emit even with `site-url` set — see §12).

---

## 11. CI

Two workflows under `.github/workflows/`:

| Workflow | Trigger | Does |
|---|---|---|
| **`publish.yml`** | push to `main`, manual | Checks out, installs Quarto + Python deps, `quarto render`, pushes `_book/` → `gh-pages` branch |
| **`execute-notebooks.yml`** | manual only, or PR | Spins up Python 3.13, runs `scripts/run_all_notebooks.py` which `jupyter nbconvert --execute --inplace` on each notebook. 180 s per-cell timeout, 600 s per-notebook. **Do not add `!git clone` / `!curl` / `!ssh` cells — they hang CI.** Use ```bash fences |

After `publish.yml` finishes, GitHub's own **`pages build and deployment`** workflow fires automatically (watches `gh-pages`). Total chain: push → publish (~60 s) → pages deploy (~30 s) → live.

Verify live: `curl https://airina-labs.github.io/python-for-science/?cb=$(date +%s)`.

---

## 12. Gotchas

Full catalog in `~/.claude/projects/.../memory/reference_quarto_pandoc_gotchas.md`. The ones that will bite you first:

### Rendering

- **Page-level `include-in-header` REPLACES book-level in Quarto — it does not merge.** If a page defines its own `format.html.include-in-header`, you lose the book-level fonts block. Duplicate the Google Fonts preconnect + preload + stylesheet links into every per-page `include-in-header` that exists (currently: `index.qmd`, `curriculum.qmd`, `map.qmd`, `404.qmd`).
- **Never hand-write `og:*` meta in `include-in-header`.** Once `open-graph: true` + `site-url:` + `image:` are set at the book level, Quarto auto-generates the full OG/Twitter set. Hand-written tags coexist with the auto set and crawlers pick one unpredictably.
- **`title-block-style: none` does NOT suppress the title-block `<h1>` in book format.** For semantic single-h1 compliance, demote the content's heading (`# …` → `## … {.my-class}`) and restyle via `.my-class`.
- **`<link rel="canonical">` is NOT auto-emitted** even with `site-url:` set. Add manually in `include-in-header`.
- **Pandoc lowercases SVG `viewBox`** in raw-HTML blocks (`<svg viewBox="0 0 24 24">` becomes `viewbox="0 0 24 24"` on disk, SVG spec is case-sensitive, icon renders at native (huge) size). **Externalize all SVGs to `.svg` files**; reference via `<img>`, `background-image`, or `mask-image`. Files loaded directly are untouched by Pandoc.
- **Pandoc duplicates multi-line `<a>` blocks inside fenced divs.** Wrap in `` ```{=html} `` raw-HTML fence.
- **Network-call cells hang CI.** `!git clone` / `!curl` / `!ssh` / `!wsl` cells will hit the 180 s per-cell timeout. Use ```bash fences instead.

### CSS

- **`code:not(pre code)` beats `p code, li code` on specificity.** The `:not()` argument's specificity adds to the selector: `code:not(pre code)` = (0,0,0,3). Plain `p code` = (0,0,0,2). Boost prose-code selectors with an extra class (e.g. `.learn-block li code`) or `!important`.
- **Quarto reboot's `p code:not(.sourceCode) { background-color: #24292e; padding: .2em }`** has specificity (0,0,1,2). Beats plain `p code` at (0,0,0,2). On cream backgrounds this makes code pills invisible. Boost specificity + `!important`.
- **CSS `counter-reset` doesn't merge across rules — last wins.** Declare all counters in a single rule: `main.content { counter-reset: figure section-h2 margin-note; }`.

### Deploy

- **Two CI workflows per push.** `publish.yml` finishes → GitHub's own `pages build and deployment` picks up. Total ~90–180 s.
- **`gh run watch` 502s occasionally on log-view.** Retry or fall back to `gh run list --json conclusion,status`.
- **Playwright caches stale CSS** across screenshot runs. Recreate the Chromium context per shot; if a shot looks wrong, delete and re-shoot.

---

## 13. Conventions

### Commits

- Lowercase imperative subject.
- Blank line, then body wrapped at ~72 chars.
- Scope prefix welcome: `fix(mobile): …`, `editorial: …`, `hero/lorenz: …`.
- **Never add `Co-Authored-By: Claude …` or `Co-Authored-By: … Anthropic …` trailers.** Per umbrella CLAUDE.md, same rule for PR bodies, issue bodies, release notes, LaTeX acknowledgements, and any contributor list file.

### Direct push to main

No PR gate on this repo. Verify locally, push, watch CI. Hooks will prompt before any `git push` and surface the identity in use (should be `ai-technipreneurs` for this repo).

### Sentinel pattern

Every notebook-mutating script embeds a sentinel string in the cell(s) it changes:

```python
SENTINEL = "batch<N>:<key>-v1"
if SENTINEL in cell_text(cell):
    return "unchanged"
```

New script? Pick a unique sentinel. Re-run should be a no-op on already-mutated notebooks.

### GitHub identity

This repo lives under `AIRINA-Labs`. Remote URL `git@github-airina-labs:AIRINA-Labs/python-for-science.git`. Local `git config` must be:

```
user.name  = ai-technipreneurs
user.email = ai.technipreneurs@gmail.com
```

(Set per-repo, not globally.) The `gh` CLI needs `gh auth switch --user ai-technipreneurs` before `gh pr …` or `gh issue …` commands against this repo.

### License

**The repo currently has no LICENSE file.** For an open educational course, **CC BY 4.0** is the conventional choice; **MIT** if you want the code specifically to be reusable under permissive terms. Add a `LICENSE` file at the root; once it's there, the citation block can add the license to its BibTeX note, and a footer line in `_quarto.yml`'s `page-footer` can declare it site-wide.

---

## 14. How to…

### Add a new lecture

1. Author `lectures/NN-topic.ipynb` with an H1 title cell.
2. `python scripts/add_executed_badge.py` — adds the reproducibility pill.
3. `python scripts/add_lecture_intros.py` — adds the italic intro (edit manually to taste).
4. `python scripts/inject_og_image.py` — adds `image:` to the YAML.
5. Add an entry to `COURSE_INDEX` in `assets/site-include.html` so ⌘K + time chip + Continue banner work.
6. Add an entry to `PART_OF` in `initLectureProgress()` (for the Course Map part counter).
7. Add a card to `map.qmd` under the right part.
8. Add a `<a class="lecture-row">` to `curriculum.qmd` under the right part.
9. Add the lecture file to `_quarto.yml` under the right `part`.
10. Generate the OG image: `cd scripts && NODE_PATH=../audit-reports/node_modules node generate_og_images.js` (after adding the lecture to the `JOBS` array in the script).
11. Commit, push, verify.

### Add a new SCSS module

1. Create `_sass/_my-module.scss`. Start with `/*-- scss:rules --*/`.
2. Add it to `_quarto.yml` **in both** `theme.dark` and `theme.light` lists, after `_base.scss` and before `_mobile.scss`.
3. Order matters — later overrides earlier.

### Add a new JS module to `site-include.html`

1. Add a `function initMyThing() { … }` at the bottom, inside the IIFE.
2. Add `try { initMyThing(); } catch (e) {}` to `init()`.
3. The `try/catch` keeps one failure from taking down the rest of the page.

### Regenerate OG images

```
NODE_PATH=audit-reports/node_modules node scripts/generate_og_images.js
```

Overwrites `assets/og/*.png`. Commit the PNGs.

### Trigger a notebook re-execution

```
gh workflow run execute-notebooks.yml
```

Then wait, pull, commit the updated `.ipynb` files.

### Verify OG tags live

```
curl -s https://airina-labs.github.io/python-for-science/?cb=$(date +%s) \
  | grep -oE '<meta (property|name)="(og:|twitter:)[^"]*" content="[^"]+"'
```

### Verify canonical + JSON-LD live

```
curl -s https://airina-labs.github.io/python-for-science/?cb=$(date +%s) \
  | grep -E 'rel="canonical"|application/ld\+json'
```

---

## 15. Session memory

Full session history, per-commit rationale, and the ongoing project state live under:

```
~/.claude/projects/C--Users-User-Desktop-CLAUDE-LE-TOUT-Cours-de-python/memory/
├── MEMORY.md                               # index
├── project_python_for_science.md           # project state + session log
├── reference_fancy_design_system.md        # deep dive into typography, palette, callouts, icons, badges
├── reference_quarto_pandoc_gotchas.md      # every gotcha we've paid for
├── reference_github_identity.md            # GitHub identity notes
└── (more as they accumulate)
```

Read `project_python_for_science.md` before editing — it carries the current head, the latest session's commit chain, and anything deliberately not shipped.

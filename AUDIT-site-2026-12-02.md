# AUDIT.md — current state of `AIRINA-Labs/python-for-science`

Status at commit `1afe22d` + today's chrome-trim pass, 2026-12-02.

## 1. Source structure

| Area | Files | Role |
|------|-------|------|
| `_quarto.yml` | 1 | Book project: 4 parts (Foundations, Core, Scientific, Advanced) + Supplements, html target, cosmo+darkly themes, `execute.enabled: false`, `number-sections: false` |
| `index.qmd` | 1 | Hand-written landing: hero, stat strip, start cards, curriculum grid, resources, credits |
| `styles.css` | 1 | Single flat stylesheet (~600 lines) with CSS custom properties for light + dark, banner variants, hero, cards, curriculum |
| `favicon.svg` / `assets/hero.svg` | 2 | Current navy + gold identity |
| `references.bib` | 1 | Shipped but `citeproc: false` — kept for future re-enable |
| `.github/workflows/publish.yml` | 1 | `quarto render` + publish to `gh-pages` |
| `scripts/*.py` | 5 | One-shot migration helpers, kept idempotent (rewrite_old_urls, fix_leading_triple_dash, sanitize_notebooks, trim_notebook_chrome, fix_notebook_bugs, run_all_notebooks) |
| `lectures/*.ipynb` | 18 | Lecture notebooks with embedded outputs |
| `supplements/*.ipynb` | 5 | lab-prerequisites, lab-0, challenge-{1,2,3} |

**No SCSS layer yet.** Quarto supports SCSS via theme files; the design currently ships as one CSS file alongside the stock `darkly`/`cosmo` themes. Moving to SCSS would let us express the token system more cleanly.

## 2. Theme / tokens today

Tokens live in `styles.css` under `:root` and `[data-bs-theme="dark"]`. They cover: 7-step type scale, 4 radii, 3 shadows, motion durations and easing, color palette (bg × 3 tiers, ink × 3 tiers, accents × 3, rules × 2, 11 banner edge/tint pairs).

Issues with the current token system:
- No explicit 4/8pt spacing scale — margins and paddings are ad-hoc values.
- No designated `fg-on-accent` token — contrast on gold buttons relies on hex literals.
- Font sizes are partly fluid (`clamp()` on hero), partly fixed — not a cohesive scale.
- Line-height not tokenized.
- Z-index not centralized.

## 3. Top 10 UX / visual problems (post-trim)

Ordered by impact on reading experience, highest first.

1. **No on-page right-side TOC.** `toc: true` enables it but on the current layout the TOC collides with the sidebar in narrow viewports. The brief asks for a right-rail TOC on desktop + progress indicator — not present.
2. **No prev/next lecture cards** at the bottom of each lecture. Quarto defaults ship text-only nav links; the brief wants styled cards with titles.
3. **No breadcrumb** (Part → Lecture). Only a plain H1.
4. **Reading measure too wide** on desktop — 1160px content area means prose lines of 100+ characters. Brief target is 65–75.
5. **Code cells have no language badge or copy affordance styling** beyond Quarto defaults. No visual grouping between a code cell and its outputs.
6. **Pandas DataFrame tables overflow on mobile.** No horizontal scroll container applied.
7. **Mobile sidebar is Quarto's default offcanvas** — touch targets are 32px font-size × 24px line-height = just under 44px. Brief asks for ≥ 44px.
8. **Hero aurora animation runs continuously** — no `prefers-reduced-motion` respect.
9. **Focus states are Quarto defaults**, not aligned with the gold accent. Keyboard-nav users see Bootstrap's blue ring on gold-tinted cards — inconsistent.
10. **Figures from matplotlib** render as plain `<img>` with white matplotlib backgrounds against the dark page. Not theme-aware (Matplotlib never knows it's being displayed on #050816).

## 4. Content problems (pre-content-audit)

Pre-identified before the formal `CONTENT_AUDIT.md` pass:

- **Lectures 01, 03 depend on external files** (`hello.py`, `testfile.txt`) created by earlier cells. Clean-env execution fails. Needs either creating the files at the top or inline `%%writefile` cells.
- **Lecture 07 uses `input()`** at least once — blocks headless execution.
- **Lecture 11 Heaviside example** calls a scalar function with an array → intentional-looking `ValueError`. If intentional, cell should be tagged `raises-exception`; if not, fix the logic.
- **Lab-0 has many markdown cells mis-labelled as code** — displays markdown source as code in rendered HTML. Residual from legacy.
- **4 lectures still ship pre-existing mashed code cells** (newlines were stripped before migration): 17-data-apis has 9 such cells, lab-0 has 3+. Teaching value of these cells is lost.
- **Deprecated imports / idioms not audited yet.** Need to check for `np.float`, `np.int`, `pd.read_csv` `squeeze=True`, `.ix[]`, `os.path` where `pathlib` fits, `%`-formatting vs f-strings. Requires the formal audit.
- **Francophone resources** (In2Py, Atelier-3P, two book references) — URLs look valid but not verified against current state.
- **Version pin missing.** No `requirements.txt` or `environment.yml` documenting what Python / NumPy / pandas were used to generate the embedded outputs. Breaks the brief's reproducibility requirement.

## 5. Notebook chrome state (this pass)

Before today's trim: every lecture carried ~20 inline-style HTML banners with hard-coded light-mode backgrounds.

After today's trim (`scripts/trim_notebook_chrome.py`):
- **Removed entirely**: `banner-course-header` (instructor/email/affiliation/progress dots), `banner-toc` (hand-rolled TOC), `banner-index-link` (Course Index chip), `banner-end` (end-of-lecture celebration), inline `banner-back-to-toc` links.
- **Reformatted**: `banner-objective` and `banner-takeaway` unwrapped into a lean `.learn-block` with a mono-case "WHAT YOU'LL LEARN" / "KEY TAKEAWAYS" eyebrow — no background, just a thin gold left border.
- **Kept, now theme-aware**: `banner-summary`, `banner-resources`, `banner-exercise`, `banner-real`, `banner-practice`, `banner-bridge`, `banner-concepts`. Each has a translucent background that respects the theme.

**548 markdown cells touched across 22 notebooks.** No code cells touched.

## 6. Performance baseline (not yet measured)

Lighthouse not run on the deployed site yet. Known risks:
- Google Fonts import adds ~2 round-trips before paint.
- Hero SVG is 6.5 KB — fine, but inlined would be instant.
- No image lazy-loading directives.
- `_book/` includes `site_libs/` which is Quarto's shipped JS/CSS — most of it isn't used by the custom design.

Mobile Lighthouse score target per brief: ≥ 90 Performance and Accessibility.

## 7. What works today

- Build pipeline is fast (~45 s CI render + deploy to gh-pages).
- Notebooks render with their embedded outputs — no CI Python dependency.
- Dark / light toggle works and tokens flip cleanly on the landing.
- Navy + gold palette feels on-brand for a scientific course.
- Banner sanitization + chrome trim means no more light-background-on-dark-page unreadable regions.
- Idempotent scripts give future notebook imports a repeatable migration path.

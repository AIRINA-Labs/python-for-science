# PERF_PROPOSAL.md — pushing mobile Lighthouse ≥ 90

Status: **proposal, not implemented.** Mobile performance scores currently sit at 41–54 per page, dragged down by bundle size + render-blocking requests + cache headers we don't control. This document is a concrete plan with effort estimates.

## Current state (2026-12-03, airina-labs.github.io/python-for-science/)

| Page | Perf | A11y | Best-Prac | SEO |
|------|------|------|-----------|-----|
| landing | 54 | 96 | 100 | 91 |
| 00-shell | 49 | 96 | 100 | 82 |
| 12-matplotlib | 41 | 100 | 100 | 82 |

A11y target (≥ 95) **met**. Perf target (≥ 90 mobile) **not met**, and the deltas trace to platform-level issues.

## Where the perf goes

Lighthouse breakdown of the top offenders on a lecture page:

| Issue | Savings | Who owns it |
|-------|---------|-------------|
| `use-efficient-cache-lifetimes` | ~460 s of cache | GitHub Pages serves `Cache-Control: max-age=600`. Not configurable. |
| `render-blocking-requests` | ~2.1 s | Bootstrap theme CSS (525 KB) + Google Fonts CSS blocks the critical path. |
| `unused-css` | ~310 KB | Quarto bundles the full `cosmo` and `darkly` themes; we use maybe 15% of each. |
| `legacy-javascript` | ~6.0 s | Quarto ships jQuery, Bootstrap collapse, Popper, Tippy, headroom, zenscroll. |
| `main-thread-work` | ~15 s | Quarto's search index + sidebar init + theme toggle logic. |
| `font-display` | ~165 ms | Fonts preload link doesn't carry `font-display: swap` hint even though the stylesheet does. |

## Why these are hard

GitHub Pages serves a fixed response header set. You can't set `Cache-Control: max-age=31536000` for anything. The only workarounds are: migrate hosting (Cloudflare Pages, Vercel, Netlify — all free for public sites), or accept the 460 s score hit.

Everything else originates from the Quarto base themes. Quarto's HTML template pulls in the Bootstrap bundle unconditionally, and the SCSS compiler emits the base theme as a single blob. To trim it we'd need to fork the theme files and hand-prune the SCSS.

## Path A — stay on Quarto, fork the theme (medium effort)

Two things to fork:

1. **Base theme SCSS.** Pull `cosmo` and `darkly` from Bootswatch, strip the `_navbar`, `_breadcrumb`, `_pagination`, `_card`, `_modal`, `_tooltip`, `_popover` partials we don't use. Expected CSS-size cut: 300–400 KB per theme → under 150 KB.
2. **Quarto's HTML template.** Fork `quarto-html` from the Quarto repo, remove the jQuery and Bootstrap JS references, replace sidebar-toggle JS with the ~20 lines we actually need. The search index can move to lunr.js (10 KB) instead of fuse.js + autocomplete (~90 KB combined).

Estimated effort: **1–2 days** for a careful hand-trim + verification against each lecture type (text-heavy, figure-heavy, table-heavy). Risk: every Quarto upgrade may re-inject the removed assets; the fork has to be re-applied.

Expected post-fork Lighthouse mobile: **Perf 75–85**, still below 90 because of GitHub Pages cache.

## Path B — migrate hosting (low effort, biggest perf win)

Move the site to **Cloudflare Pages** or **Vercel** (both free for public). Set `Cache-Control: public, max-age=31536000, immutable` on hashed assets, `s-maxage=60` on HTML. The `use-efficient-cache-lifetimes` audit disappears entirely.

Combined with Path A, Lighthouse mobile Perf should hit 92–96.

Estimated effort: **half a day** — redirect `airina-labs.github.io/python-for-science/` CNAME-style to the new host, or publish both and deprecate the gh-pages link. Impact on the AIRINA-Labs GitHub identity: none. CI workflow stays the same; only the deploy target changes.

## Path C — switch generator (highest effort, best control)

Migrate off Quarto to a leaner Jupyter-to-HTML pipeline:

- **Astro + astro-mdx + a thin nbconvert step** → ships as a pure static site with < 50 KB of JS.
- **Writer's / Pandoc / nbconvert → static** → fully custom; skip the SCSS token work's existing ROI.

Estimated effort: **2–4 weeks** of migration. Would require rebuilding the SCSS design system against whatever templating language the new generator uses, re-wiring the CI, re-testing every lecture. We'd lose the Quarto-native right-rail TOC, search index, cross-reference engine.

## Recommended sequence

1. **Path B first** (hosting migration). Half a day, immediate +15–20 Perf points, zero risk to A11y / content.
2. **Path A on top** (fork Quarto theme). One week after migration settles, prune the themes and the JS bundle. Another +10–15 Perf points.
3. **Path C only if Quarto ever blocks something architecturally** we can't work around.

Both Path A and Path B preserve every current content / design / CI investment. Path C discards most of the Quarto-level work.

## What I did not do this session

Nothing from this document is implemented on `main`. The redesign + content + a11y work landed. Perf plan is deferred pending the hosting decision from the author.

If you want me to execute: Path B needs the new hosting account + DNS; Path A can proceed on a `perf-quarto-fork` branch without any external setup.

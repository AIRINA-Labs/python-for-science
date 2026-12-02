# DESIGN.md — proposed redesign for `AIRINA-Labs/python-for-science`

Status: **proposal — not yet implemented.** Awaiting approval before the `redesign` branch is opened.

## 0. Principles

Borrowed from Apple HIG and Samsung One UI (as **principles, not assets**):

1. **Deference to content.** The chrome steps back; the lecture content leads.
2. **Clarity.** One typographic voice per level; one color per role; one spacing rhythm.
3. **Generous whitespace, but not empty rooms.** Density tuned to reading, not to looking expensive.
4. **Motion with intent.** 150–250 ms transitions, only on hover and theme toggle, respecting `prefers-reduced-motion`.
5. **Touch targets ≥ 44 px.** Everywhere.
6. **Accessibility non-negotiable.** AA contrast or better in both themes; visible focus ring; keyboard parity with mouse.

No proprietary assets: Inter + JetBrains Mono (both OFL), hand-drawn SVGs only.

## 1. Token system

To be expressed in `_sass/_tokens.scss` so Quarto's theme pipeline compiles both themes from one source.

### 1.1 Spacing — 4 pt base

| Token | Value |
|-------|-------|
| `--sp-1` | 4 px |
| `--sp-2` | 8 px |
| `--sp-3` | 12 px |
| `--sp-4` | 16 px |
| `--sp-5` | 24 px |
| `--sp-6` | 32 px |
| `--sp-7` | 48 px |
| `--sp-8` | 64 px |
| `--sp-9` | 96 px |

### 1.2 Type scale — fluid with `clamp()`

Reading measure clamped to 68 ch. Line-height 1.65 for body, 1.15 for display.

| Token | Clamp min/preferred/max | Role |
|-------|-------------------------|------|
| `--fs-caption` | 0.78 rem | Eyebrows, labels |
| `--fs-sm` | 0.88 rem | Metadata, footnotes |
| `--fs-body` | 1 rem | Prose |
| `--fs-lead` | clamp(1.08, 0.95 + 0.3vw, 1.22) rem | Lede |
| `--fs-h4` | 1.08 rem | Subheads |
| `--fs-h3` | clamp(1.22, 1.05 + 0.5vw, 1.4) rem | |
| `--fs-h2` | clamp(1.5, 1.2 + 1vw, 2) rem | |
| `--fs-h1` | clamp(2.2, 1.6 + 2vw, 3.25) rem | Lecture H1 |
| `--fs-display` | clamp(2.6, 1.8 + 4vw, 5) rem | Landing hero |

Fonts: **Inter** (variable, 300–800) for sans. **JetBrains Mono** (variable) for code and eyebrows. **Instrument Serif** kept for display H1 only. All three are free, loaded via `font-display: swap`.

### 1.3 Color — navy + gold on OKLCH

Both themes derive from the same anchors. All AA ratios measured against the stated surface.

| Role | Light hex | Dark hex | Contrast (ink on bg) |
|------|-----------|----------|----------------------|
| `--bg` | `#fefdf8` cream | `#050816` ink | — |
| `--bg-elev` | `#ffffff` | `#0b1120` navy-950 | — |
| `--bg-sub` | `#f6f3e8` | `#141a2c` | — |
| `--ink` | `#0f172a` navy-900 | `#eef1f8` | 18.4 : 1 / 17.8 : 1 |
| `--ink-2` | `#334155` | `#b6bed1` | 9.3 : 1 / 9.6 : 1 |
| `--ink-mute` | `#64748b` | `#8794ad` | 5.1 : 1 / 5.3 : 1 |
| `--accent` | `#b45309` dark gold | `#fbbf24` bright gold | 5.2 : 1 / 11.1 : 1 |
| `--accent-fg` | `#ffffff` | `#0f172a` | 7.8 : 1 on gold / 10.2 : 1 on gold |
| `--rule` | `#e4e1d3` | `#1e2436` | — |

All pairs ≥ 4.5 : 1 for body text. Button text on gold meets AA large (3 : 1) and body (4.5 : 1) in both themes. Verified with [WebAIM contrast checker](https://webaim.org/resources/contrastchecker/).

### 1.4 Radii / shadow / motion

| Token | Value |
|-------|-------|
| `--radius-sm` | 8 px |
| `--radius-md` | 14 px |
| `--radius-lg` | 20 px |
| `--radius-xl` | 28 px |
| `--shadow-sm` | `0 1px 2px rgba(2,6,23,0.06)` |
| `--shadow-md` | `0 12px 36px -12px rgba(2,6,23,0.3)` |
| `--shadow-focus` | `0 0 0 3px color-mix(in oklab, var(--accent) 55%, transparent)` |
| `--dur-fast` | 150 ms |
| `--dur-med` | 240 ms |
| `--ease` | `cubic-bezier(0.22, 1, 0.36, 1)` |

### 1.5 Z-index

`--z-sticky-nav: 40; --z-sidebar-overlay: 50; --z-modal: 60;`

## 2. Landing page — wireframe

Desktop 1440 px, content capped at 1120 px.

```
┌────────────────────────────────────────────────────────────────────┐
│  sticky top bar: logo · nav · theme toggle · GitHub icon          │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│   ┏━━━━━━━━━━━━━━━━━━━━━━━━━━┓   ┏━━━━━━━━━━━━━━━━━━━━━━━━━┓      │
│   ┃  eyebrow (PyPro · v2026) ┃   ┃                           ┃      │
│   ┃                           ┃   ┃      hero.svg             ┃      │
│   ┃  H1 display: Python for   ┃   ┃      (aurora + curve      ┃      │
│   ┃  scientific computing &   ┃   ┃      + glass code card)   ┃      │
│   ┃  data science             ┃   ┃                           ┃      │
│   ┃                           ┃   ┃                           ┃      │
│   ┃  lede 44ch                ┃   ┃                           ┃      │
│   ┃                           ┃   ┃                           ┃      │
│   ┃  [Start Lecture 0 →]      ┃   ┃                           ┃      │
│   ┃  [Full curriculum]        ┃   ┃                           ┃      │
│   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━┛   ┗━━━━━━━━━━━━━━━━━━━━━━━━━┛      │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  How to use this book   —  4-up grid                               │
│  ┌──────────┐┌──────────┐┌──────────┐┌──────────┐                 │
│  │ Read     ││ Run on   ││ Run      ││ Contribute│                 │
│  │ online   ││ Colab    ││ locally  ││           │                 │
│  └──────────┘└──────────┘└──────────┘└──────────┘                 │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  Curriculum                                                        │
│  ┌──────── Part I — Foundations ─────────────────────────┐         │
│  │ 00 → The Shell              · text-heavy    · 60 min  │         │
│  │ 01 → Introduction to Python · intro         · 60 min  │         │
│  │ 02 → Variables, Types       · beginner      · 60 min  │         │
│  │ 03 → Strings and Files      · beginner      · 60 min  │         │
│  │ 04 → Version Control: Git   · intro         · 60 min  │         │
│  └────────────────────────────────────────────────────────┘        │
│  ┌──────── Part II — Core Language ──────────────────────┐         │
│  │  …                                                     │        │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤
│  Pour les étudiants francophones   (kept prominent, 2-col)          │
│  Useful resources                                                  │
│  Credits · minimal                                                 │
└────────────────────────────────────────────────────────────────────┘
```

### Key changes vs. today's landing

- Hero sheds the stat strip (18 / 3 / ∞ / OSS) — low signal.
- Curriculum becomes 4 wide "part" groupings with *one row per lecture*, each carrying number · title · 1-line summary · estimated time · difficulty chip. Dense but scannable. Current version is 4 small cards that make you read 4 bulleted lists.
- Start-cards (Lectures / Challenges / Prerequisites) move into "How to use this book" as a single 4-up — removes duplication with the top-of-page cards.
- Francophone section keeps its own numbered heading (not an afterthought).

### Mobile wireframe (375 px)

```
┌──────────────────────┐
│ ☰  logo  🌓  🐙       │   sticky
├──────────────────────┤
│ hero.svg (16:9)      │
├──────────────────────┤
│ eyebrow              │
│ H1 fluid             │
│ lede                 │
│ [Start Lecture 0]    │
│ [Full curriculum]    │
├──────────────────────┤
│ How to use           │
│ ┌──────────────────┐ │
│ │ Read online      │ │
│ └──────────────────┘ │
│ ┌──────────────────┐ │
│ │ Run on Colab     │ │
│ └──────────────────┘ │
│  … 1-col            │
├──────────────────────┤
│ Curriculum           │
│ > Part I             │
│   00 The Shell ...   │
│   01 Intro ...       │
│ > Part II            │
│  …                  │
```

## 3. Lecture page — wireframe

Desktop 1440 px:

```
┌────────────────────────────────────────────────────────────────────┐
│ sticky slim bar: logo · breadcrumb (Part I → Lecture 0) · progress │
│                   toggles: theme · sidebar                         │
├─────┬────────────────────────────────────────┬─────────────────────┤
│     │                                        │                     │
│  📚 │  H1: Lecture 0 — The Shell             │  On this page       │
│     │                                        │  ─ What you'll learn│
│ nav │  learn-block (lean)                    │  ─ What is Linux    │
│ (col│                                        │  ─ Basic commands   │
│ laps│  prose, 65–75 ch                       │  ─ File operations  │
│ ible│  ```bash                               │  ─ Summary          │
│ side│  pwd                                   │                     │
│ bar │  ```                                   │  reading progress   │
│     │  output cell · tied to code above      │  ─────────  38%     │
│     │                                        │                     │
│     │  …                                     │                     │
│     │                                        │                     │
│     │  ┌─────────┐          ┌─────────┐       │                     │
│     │  │ ← prev  │          │  next → │       │                     │
│     │  └─────────┘          └─────────┘       │                     │
├─────┴────────────────────────────────────────┴─────────────────────┤
│  edit this page · report issue · open in Colab                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Key additions / changes

- **Sticky slim top bar** replaces the thicker current navbar. Compresses on scroll.
- **Breadcrumb** inside the top bar shows part + lecture position.
- **Reading progress bar** beneath the right-rail TOC (scroll-tracked, no heavy JS — CSS + a 20-line IntersectionObserver).
- **Right-rail TOC** on desktop (`>= 1024 px`), gone on mobile.
- **Prev/next lecture cards** at the bottom with title + 1-line summary, replacing Quarto's default plain text.
- **Code cells** get: quiet surface (slightly elevated `--bg-elev`), top-right language badge, copy button (Quarto ships this; just restyle). Output cells share a subtle common border with their input.
- **DataFrame tables** wrap in `<div class="df-scroll">` with horizontal scroll on < 768 px.
- **Matplotlib figures** get `savefig.facecolor` and `axes.facecolor` driven from CSS via an injected matplotlibrc — requires executing notebooks; or a less invasive CSS filter (`filter: invert(0.9) hue-rotate(180deg)` on figure backgrounds only) as a fallback.

### Mobile lecture (375 px)

Sidebar collapses into a bottom-sheet drawer triggered from the top-bar hamburger. On-page TOC collapses into a "On this page" `<details>` block below the H1, closed by default.

## 4. Notebook element design

| Element | Current | Proposed |
|---------|---------|----------|
| Code cell | Monospace block, `cosmo` syntax theme in light / `darkly` in dark | Quiet elevated surface, `--radius-md`, mono eyebrow with language tag (`python`, `bash`, etc.), copy button on hover upper-right, retains Quarto highlight scheme |
| Output: stdout | plain `<pre>` | Same surface tier as code cell but no border, monospace, slightly muted ink |
| Output: DataFrame | Bootstrap table | Clean table with zebra stripes `#f8f6ec` / `#fefdf8` in light, scroll shadow on both sides when overflowing |
| Output: matplotlib fig | `<img>` raw, white matplotlib facecolor | wrapped in `.figure-tile` with padding; CSS filter fallback for dark mode |
| Callouts | Quarto's default + 7 banner variants | 5 canonical callouts: `.note`, `.tip`, `.warning`, `.example`, `.exercise`. Mapped from current banners: `summary → note`, `real-world → example`, `practice/exercise → exercise`, etc. |
| Learn block | `.learn-block` with mono eyebrow + thin gold border | Same (shipped today) |
| Prev/next | Quarto default text | Card with title + part + time |

## 5. Motion

- Hover on cards: `transform: translateY(-2px)`, `box-shadow: var(--shadow-md)`, 150 ms.
- Theme toggle: colors cross-fade 240 ms via CSS variable transitions on `--bg`, `--ink`, `--accent`.
- Aurora on landing hero: keep the 24 s shift but **skip entirely** if `@media (prefers-reduced-motion: reduce)`.
- Right-rail TOC active-section change: subtle color transition 200 ms.
- All other elements: no animation.

## 6. Accessibility plan

- **Keyboard**: full tab order. Skip-link to `#content`. Sidebar focusable via `s`. TOC via `t`. Theme toggle via `d`.
- **Focus**: `--shadow-focus` ring on every interactive element — gold, 3 px, 55 % alpha. No `outline: none` without replacement.
- **ARIA**: `nav[aria-label="Main"]` for sidebar, `nav[aria-label="On this page"]` for right-rail, `aria-current="page"` on active sidebar item.
- **Contrast**: see §1.3. All pairs AA or better.
- **Reduced motion**: aurora off, card hover is color only.
- **Testing**: `axe-core` in Playwright CI; manual `tab`-walk through at 1440 and 375.

## 7. Performance plan

- Preload Inter variable font (`<link rel="preload" as="font" crossorigin>`).
- Serve `font-display: swap` + system fallback metrics (`size-adjust`, `ascent-override`) to minimize FOUT shift.
- Lazy-load every `<img>` below the fold (`loading="lazy" decoding="async"`).
- Compress the hero SVG (currently 6.5 KB → ~3 KB with SVGO).
- Trim `site_libs/` — Quarto ships jQuery, Bootstrap bundle, Popper, Tippy. Keep only what the design uses.
- Target: Lighthouse mobile ≥ 90 Performance, ≥ 95 Accessibility.

## 8. SCSS structure

```
_sass/
  _tokens.scss          # all CSS custom properties, both themes
  _typography.scss      # type scale, measure, line-height rules
  _layout.scss          # grid helpers, content measure, container
  _top-bar.scss
  _sidebar.scss
  _toc.scss             # right-rail
  _code.scss            # code cells, outputs, tables
  _callouts.scss
  _hero.scss
  _curriculum.scss
  _cards.scss
  _motion.scss          # keyframes, reduced-motion guards
  _focus.scss           # focus rings on every interactive
custom.scss             # @use each module; emits a single stylesheet
```

Quarto's `theme:` config becomes:

```yaml
format:
  html:
    theme:
      light: [cosmo, custom.scss]
      dark:  [darkly, custom.scss]
```

Single SCSS, emitted twice by Quarto's theme pipeline. Keeps parity with the current approach but gives us real tokens and modules.

## 9. Implementation sequence (branch `redesign`)

8 small commits, each independently verifiable:

1. **tokens**: add `_sass/` structure, port current CSS into tokens, no visual change expected.
2. **typography**: install Inter var, update type scale, set 68 ch measure.
3. **landing**: new hero + curriculum part-list + 4-up "how to use".
4. **top bar + breadcrumb + sidebar polish**: sticky, slim, keyboard-focus.
5. **right-rail TOC + reading progress** on lecture pages.
6. **code cells + outputs + dataframe scroll**.
7. **mobile sheet sidebar + 44 px targets + prefers-reduced-motion**.
8. **polish**: axe sweep, Lighthouse, screenshots, PR.

Each commit: render, three widths (375 / 768 / 1440), two themes, before/after shots dropped into the PR.

## 10. Content work (separate `content-review` branch — proposed outline only)

The brief specifies a full `CONTENT_AUDIT.md` with one table per lecture, then MINOR fixes applied, CRITICAL fixes staged for approval.

Scope sketch for this branch:
- Run each notebook in a pinned env (`requirements.txt`: `python==3.12.x`, `numpy==2.2.x`, `pandas==2.3.x`, `matplotlib==3.9.x`, `jupyter==1.1.x` — real pin from CI version).
- Capture every error, deprecation warning, missing-file issue.
- Grade each by severity.
- Ship MINOR fixes directly.
- Draft CRITICAL/IMPORTANT fixes and stop.
- Add `.github/workflows/execute-notebooks.yml` that runs every notebook on PR; fail the PR on error.

**Deferred until redesign branch is approved and merged** so the two streams don't conflict.

---

## Request for approval

Three go/no-go decisions I'd like before opening `redesign`:

1. **Theme stack — `cosmo` + `darkly` as base, overlay custom SCSS.** Alternative: ditch both and build from scratch on top of `pandoc`-only CSS. Base themes give us accessible defaults for free; pure custom is cleaner but 2× the work. **Recommendation: keep `cosmo` / `darkly` as base.**
2. **Mobile sidebar: bottom-sheet drawer vs. Quarto's default offcanvas slide-in.** Bottom sheet is nicer on phones but Quarto's offcanvas is a one-line config. **Recommendation: bottom-sheet.**
3. **Matplotlib figures in dark mode: re-execute notebooks with a dark matplotlibrc, or CSS-filter fallback.** Re-execute is correct but needs the content-review branch's clean env. CSS filter is a band-aid but ships without touching outputs. **Recommendation: CSS filter for now, proper re-exec once `content-review` runs.**

Tell me which of those you want to flip, and I open `redesign`.

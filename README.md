# PyPro-SCiDaS — Python for Scientific Computing & Data Science

18-lecture Python course by **Yaé Ulrich Gaba**.

🌐 **Live site:** <https://airina-labs.github.io/python-for-science/>

## Build locally

```bash
quarto render           # builds the book into _book/
quarto preview          # live-reload preview on http://localhost:xxxx
```

Quarto ≥ 1.4 is required. See <https://quarto.org/docs/get-started/>.

## Deploy

Push to `main` triggers `.github/workflows/publish.yml`, which renders the book and deploys to the `gh-pages` branch.

## Repository layout

- `index.qmd` — landing page
- `lectures/` — the 18 lecture notebooks (`00-shell.ipynb` → `17-data-apis.ipynb`)
- `supplements/` — prerequisites lab, lab 0, three challenges
- `_quarto.yml` — book configuration (chapters, theme, execution policy)
- `styles.css` — custom CSS layered over the `cosmo` theme
- `references.bib` — bibliography

Notebooks ship with their outputs embedded; `execute.enabled: false` in `_quarto.yml` means Quarto renders them as-is without re-running kernels.

## Successor to the archived `python_website`

This repo replaces <https://github.com/ai-technipreneurs/python_website>, which is now archived and frozen at its final Jupyter Book v1 state.

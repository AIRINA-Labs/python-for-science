"""Passe Quarto polish 2 — fig-alt / fig-cap / label pour les cellules de figures L12.

Scope : les 4 cellules de L12 qui produisent une figure sans annotation
fig-alt (cells 52 3D surface, 64 2-panel STEM, 69 grouped bar chart,
71 pyplot vs OO demo). Pour chacune, ajoute en tete :
  #| label: fig-<slug>
  #| fig-cap: "<caption>"
  #| fig-alt: "<alt>"

Les 17 cellules L12 qui ont deja fig-alt sont laissees telles quelles
(leurs captions sont manuelles, pas de sens de les regenerer par script).

Idempotent via sentinel `passe-quarto-figs-v1`.
"""
from __future__ import annotations
import nbformat
import re
import sys
import io
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-quarto-figs-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


# cell_index -> (label, fig_cap, fig_alt)
# Identified by fingerprint snippet (robust to minor edits)
L12_FIG_ANNOTATIONS = [
    {
        "fingerprint": "ax.plot_surface(X, Y, Z, rstride=1, cstride=1, cmap=plt.cm.viridis)",
        "label": "fig-3d-surface-sine",
        "fig_cap": "3D surface plot of $z = \\sin(\\sqrt{x^2 + y^2})$ rendered with Matplotlib's `plot_surface` on a uniform grid.",
        "fig_alt": "3D perspective rendering of a rippled surface centered at the origin, with concentric peaks and troughs decaying outward.",
    },
    {
        "fingerprint": "fig, (ax_time, ax_freq) = plt.subplots",
        "label": "fig-signal-and-spectrum",
        "fig_cap": "Noisy resonator signal (top) with its Gaussian-smoothed and ground-truth curves overlaid; power spectrum (bottom, log-y) with the resonance frequency $f_0 = 5$ Hz marked.",
        "fig_alt": "Two-panel figure. Top: a 5 Hz sinusoid in orange, buried in gray noise, with a smoothed blue curve recovering the periodic structure. Bottom: power spectrum on log-y showing a sharp peak at 5 Hz above a flat noise floor.",
    },
    {
        "fingerprint": '# [auto-doc: Grouped bar chart with error bars]',
        "label": "fig-grouped-bar-errorbars",
        "fig_cap": "Grouped bar chart comparing three trials across four experimental conditions, with symmetric error bars.",
        "fig_alt": "Four groups of three bars each on a categorical x-axis. Heights increase roughly from condition A to D; each bar carries a short vertical error bar.",
    },
    {
        "fingerprint": "# State-machine style\nplt.plot(x, np.sin(x))",
        "label": "fig-pyplot-vs-oo-sine",
        "fig_cap": "Side-by-side rendering of $\\sin(x)$ on $[0, 2\\pi]$ using the state-machine `plt.plot` API and the object-oriented `fig, ax = plt.subplots()` API — same output, different code paths.",
        "fig_alt": "Two identical sine curves over the interval 0 to 2 pi, demonstrating that the pyplot state-machine API and the object-oriented API produce the same figure.",
    },
]


def annotate_cell(src: str, label: str, fig_cap: str, fig_alt: str) -> tuple[str, bool]:
    """Prepend Quarto directive comments to the cell source, after any
    existing #| directives. Return (new_src, changed)."""
    # Idempotence : if any of our expected lines already present, skip
    if (f"#| label: {label}" in src
        or f'#| fig-cap: "{fig_cap[:40]}' in src):
        return src, False

    lines = src.splitlines(keepends=False)
    # Find the end of the leading #| block (if any)
    insert_idx = 0
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped.startswith("#|"):
            insert_idx = i + 1
        elif stripped == "" and insert_idx > 0:
            # empty line still in directive block header area
            continue
        else:
            break

    directive_block = [
        f"#| label: {label}",
        f'#| fig-cap: "{fig_cap}"',
        f'#| fig-alt: "{fig_alt}"',
    ]
    new_lines = lines[:insert_idx] + directive_block + lines[insert_idx:]
    return "\n".join(new_lines), True


def main() -> int:
    nb_path = ROOT / "lectures" / "12-matplotlib.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        print("L12 fig annotations: unchanged")
        return 0

    changes = 0
    for c in nb.cells:
        if c["cell_type"] != "code":
            continue
        src = cell_src(c)
        for ann in L12_FIG_ANNOTATIONS:
            if ann["fingerprint"] in src:
                new_src, changed = annotate_cell(
                    src, ann["label"], ann["fig_cap"], ann["fig_alt"],
                )
                if changed:
                    c["source"] = new_src
                    changes += 1
                    print(f'  annotated: {ann["label"]}')
                break  # one annotation per cell

    if changes:
        mark_sentinel(nb)
        nbformat.write(nb, nb_path)
    print(f"L12: {changes} figure cell(s) annotated with label + fig-cap + fig-alt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

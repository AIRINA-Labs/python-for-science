"""Passe 3.5 — STEM examples en L10, L11, L12.

Fil narratif : un signal scientifique produit en L10 (vectorisation d'une
trajectoire + bruit d'observation), analyse en L11 (convolution lissante
+ FFT), rendu publication en L12 (OO API, deux panels, savefig 300dpi).

Chaque leçon est autonome (noyau sépare entre notebooks), mais la
pedagogie se renforce au travers des trois.

Insertions avant les Key takeaways de chaque notebook.
Idempotent via sentinel `passe-3-5-v1`.
"""
from __future__ import annotations
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell
import sys
import io
import uuid
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SENTINEL = "passe-3-5-v1"
ROOT = Path(__file__).resolve().parent.parent


def cell_src(cell) -> str:
    s = cell.get("source", "")
    return s if isinstance(s, str) else "".join(s)


def md_cell(source: str):
    c = new_markdown_cell(source=source)
    c["id"] = uuid.uuid4().hex[:12]
    return c


def code_cell(source: str):
    c = new_code_cell(source=source)
    c["id"] = uuid.uuid4().hex[:12]
    return c


def has_sentinel(nb) -> bool:
    return SENTINEL in nb.metadata.get("pypro_passes", [])


def mark_sentinel(nb) -> None:
    passes = list(nb.metadata.get("pypro_passes", []))
    if SENTINEL not in passes:
        passes.append(SENTINEL)
    nb.metadata["pypro_passes"] = passes


def find_key_takeaways_pos(nb) -> int:
    for i, c in enumerate(nb.cells):
        if '<a id="key-takeaways">' in cell_src(c):
            return i
    return -1


# ---------------- L10 : projectile trajectory + vectorization ---------------- #

L10_STEM_CELLS = [
    md_cell(
        '<a id="stem-projectile"></a>\n\n'
        '## A STEM lens — vectorizing a projectile trajectory\n\n'
        'All the mechanics introduced so far — arrays, broadcasting, vectorization, view-vs-copy — '
        'exist to let you write physics *as formulas*, not as `for` loops. Here is the canonical move : '
        'take a kinematic problem, write the explicit loop, then collapse it to a one-line vectorized '
        'form, and verify the speedup.\n\n'
        'Problem : a projectile launched at speed $v_0$ and angle $\\theta$ under gravity $g$. '
        'The analytic solution is $x(t) = v_0 \\cos\\theta \\cdot t$, '
        '$y(t) = v_0 \\sin\\theta \\cdot t - \\tfrac{1}{2} g t^2$ — both are linear in $t$ (or quadratic), '
        'so they vectorize cleanly.\n'
    ),
    code_cell(
        "import numpy as np\n"
        "from time import perf_counter\n"
        "\n"
        "# Physical setup\n"
        "v0, theta_deg, g = 30.0, 45.0, 9.81    # m/s, degrees, m/s^2\n"
        "theta = np.deg2rad(theta_deg)\n"
        "t_land = 2 * v0 * np.sin(theta) / g     # analytic time of flight\n"
        "t = np.linspace(0, t_land, 1_000_000)   # 1M samples for a visible timing\n"
        "\n"
        "# Loop version : explicit Python, one timestep at a time\n"
        "def trajectory_loop(t):\n"
        "    x = np.empty_like(t)\n"
        "    y = np.empty_like(t)\n"
        "    for i in range(t.size):\n"
        "        x[i] = v0 * np.cos(theta) * t[i]\n"
        "        y[i] = v0 * np.sin(theta) * t[i] - 0.5 * g * t[i] ** 2\n"
        "    return x, y\n"
        "\n"
        "# Vectorized version : one line each, no Python-level loop\n"
        "def trajectory_vec(t):\n"
        "    x = v0 * np.cos(theta) * t\n"
        "    y = v0 * np.sin(theta) * t - 0.5 * g * t ** 2\n"
        "    return x, y\n"
        "\n"
        "t0 = perf_counter()\n"
        "x_loop, y_loop = trajectory_loop(t)\n"
        "t_loop = perf_counter() - t0\n"
        "\n"
        "t0 = perf_counter()\n"
        "x_vec, y_vec = trajectory_vec(t)\n"
        "t_vec = perf_counter() - t0\n"
        "\n"
        "print(f'loop        : {t_loop * 1000:7.1f} ms')\n"
        "print(f'vectorized  : {t_vec  * 1000:7.3f} ms')\n"
        "print(f'speedup     : {t_loop / t_vec:,.0f}x')\n"
        "\n"
        "# Both produce the same result (up to floating-point roundoff)\n"
        "assert np.allclose(x_loop, x_vec) and np.allclose(y_loop, y_vec)\n"
        "print('results identical:', True)\n"
    ),
    md_cell(
        'A 100-1000x speedup is typical when a tight numeric loop becomes a vectorized expression — '
        'because the loop body runs in C, not in the Python interpreter. The rule : **if the '
        'computation can be expressed as an operation on whole arrays, write it that way**. Reserve '
        '`for` loops for logic that genuinely can\'t vectorize (branching per sample, state-dependent '
        'updates, external I/O).\n'
    ),
    code_cell(
        "# Now add realistic observation noise — this becomes 'the signal we measured'.\n"
        "# Reserve a seeded RNG so results are reproducible (default_rng, NumPy 1.17+).\n"
        "rng = np.random.default_rng(42)\n"
        "y_measured = y_vec + rng.normal(0, 0.3, size=y_vec.shape)  # sigma = 0.3 m\n"
        "\n"
        "# View-vs-copy check : y_measured is an independent copy, not a view of y_vec.\n"
        "# Modifying y_vec in place would NOT affect y_measured.\n"
        "print('y_measured owns its data :', y_measured.flags.owndata)\n"
        "print('first 5 noisy samples    :', y_measured[:5])\n"
        "\n"
        "# Quick stats on the residual (what we added)\n"
        "residual = y_measured - y_vec\n"
        "print(f'residual mean   : {residual.mean():+.4f} m (expect ~0)')\n"
        "print(f'residual std    : {residual.std():.4f} m (expect ~0.3)')\n"
    ),
    md_cell(
        'In L11 we switch from this smooth-plus-noise picture to a signal-processing view : '
        'convolving the noisy data with a smoothing kernel, then extracting its frequency content '
        'with the FFT. In L12 we render both as a publication-quality figure.\n'
    ),
]


# ---------------- L11 : convolution + FFT ---------------- #

L11_STEM_CELLS = [
    md_cell(
        '<a id="stem-signal-fft"></a>\n\n'
        '## A STEM lens — convolution and FFT on a noisy signal\n\n'
        'Two operations handle 80 % of scientific signal processing : **convolution** (smoothing, '
        'moving averages, matched filters, derivatives via finite differences) and the **discrete '
        'Fourier transform** (identifying periodic components, filtering in the frequency domain). '
        'NumPy implements both with vectorized primitives that outpace any hand-rolled loop by '
        'orders of magnitude.\n\n'
        'Toy signal : a mechanical resonator at $f_0 = 5\\,\\text{Hz}$ embedded in white noise, '
        'sampled at $f_s = 500\\,\\text{Hz}$ for one second.\n'
    ),
    code_cell(
        "import numpy as np\n"
        "\n"
        "# Signal setup\n"
        "f0, f_sample, duration = 5.0, 500.0, 1.0           # Hz, Hz, seconds\n"
        "t = np.arange(0, duration, 1 / f_sample)\n"
        "n = t.size                                           # 500 samples\n"
        "\n"
        "rng = np.random.default_rng(0)\n"
        "signal_clean = np.sin(2 * np.pi * f0 * t)\n"
        "signal_noisy = signal_clean + rng.normal(0, 0.6, size=n)\n"
        "\n"
        "print(f'sampling   : {f_sample} Hz ({n} samples over {duration}s)')\n"
        "print(f'SNR (rough): {signal_clean.std() / 0.6:.2f}')\n"
    ),
    md_cell(
        '### Convolution — smoothing with a Gaussian kernel\n\n'
        '`np.convolve(signal, kernel, mode="same")` slides the kernel across the signal and '
        'returns the weighted sums. A Gaussian kernel of width $\\sigma$ acts as a low-pass filter : '
        'frequencies above $\\sim 1/(2\\pi\\sigma)$ are attenuated. For a known resonance frequency '
        '$f_0$, pick $\\sigma$ small enough to preserve $f_0$ but wide enough to average out noise.\n'
    ),
    code_cell(
        "# Build a normalized Gaussian kernel\n"
        "sigma_samples = 5                                    # width in samples\n"
        "kw = 4 * sigma_samples                               # kernel half-width\n"
        "k = np.arange(-kw, kw + 1)\n"
        "kernel = np.exp(-0.5 * (k / sigma_samples) ** 2)\n"
        "kernel /= kernel.sum()                               # unit-area normalization\n"
        "\n"
        "signal_smooth = np.convolve(signal_noisy, kernel, mode='same')\n"
        "\n"
        "# Residual after smoothing — is it close to the clean signal?\n"
        "rms_before = np.sqrt(np.mean((signal_noisy - signal_clean) ** 2))\n"
        "rms_after  = np.sqrt(np.mean((signal_smooth - signal_clean) ** 2))\n"
        "print(f'RMS error pre-smoothing : {rms_before:.3f}')\n"
        "print(f'RMS error post-smoothing: {rms_after:.3f}  ({rms_before / rms_after:.1f}x better)')\n"
    ),
    md_cell(
        '### FFT — power spectrum of the signal\n\n'
        'For real-valued signals, use `np.fft.rfft` (half the storage, half the compute of the '
        'complex-in / complex-out `np.fft.fft`). Pair it with `np.fft.rfftfreq(n, d)` to get the '
        'frequency axis in physical units. The **power spectrum** $|X(f)|^2$ shows which frequencies '
        'carry energy.\n'
    ),
    code_cell(
        "spectrum = np.fft.rfft(signal_noisy)\n"
        "freqs = np.fft.rfftfreq(n, d=1 / f_sample)\n"
        "power = np.abs(spectrum) ** 2\n"
        "\n"
        "peak_idx = power.argmax()\n"
        "print(f'spectrum shape : {spectrum.shape}  (complex; half + 1 for rfft)')\n"
        "print(f'peak frequency : {freqs[peak_idx]:.2f} Hz  (expected ~{f0} Hz)')\n"
        "print(f'peak power     : {power[peak_idx]:.1f}')\n"
        "print(f'noise floor    : {np.median(power):.2f} (median, resistant to peaks)')\n"
    ),
    md_cell(
        'Reading the spectrum : the clean signal is a single sinusoid, so its spectrum is a spike at '
        '$f_0$ ; the white noise is energy spread uniformly across all frequencies, giving a flat '
        '"noise floor". The ratio peak-over-floor is your SNR in the frequency domain, and it is far '
        'more generous than in the time domain when the signal is narrowband — which is why spectral '
        'analysis is the first thing you reach for on noisy periodic data.\n\n'
        'In L12 we render `signal_noisy`, `signal_smooth`, and the power spectrum as a '
        'two-panel publication figure.\n'
    ),
]


# ---------------- L12 : publication-ready figure ---------------- #

L12_STEM_CELLS = [
    md_cell(
        '<a id="stem-publication-figure"></a>\n\n'
        '## A STEM lens — publication-ready signal + spectrum\n\n'
        'The pyplot `plt.plot(...)` API is fine for exploration. For anything that will leave your '
        'laptop — paper, report, slide deck — switch to the **object-oriented API** : explicit '
        '`Figure` and `Axes`, fine typography, consistent units, and `savefig` with a resolution '
        'high enough to survive printing.\n\n'
        'We render the noisy signal from L11, its smoothed version, and its power spectrum, in a '
        'single two-panel figure.\n'
    ),
    code_cell(
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "\n"
        "# Rebuild the L11 signal here so this notebook is self-contained.\n"
        "f0, f_sample, duration = 5.0, 500.0, 1.0\n"
        "t = np.arange(0, duration, 1 / f_sample)\n"
        "n = t.size\n"
        "rng = np.random.default_rng(0)\n"
        "signal_clean = np.sin(2 * np.pi * f0 * t)\n"
        "signal_noisy = signal_clean + rng.normal(0, 0.6, size=n)\n"
        "\n"
        "sigma_samples = 5\n"
        "k = np.arange(-4 * sigma_samples, 4 * sigma_samples + 1)\n"
        "kernel = np.exp(-0.5 * (k / sigma_samples) ** 2)\n"
        "kernel /= kernel.sum()\n"
        "signal_smooth = np.convolve(signal_noisy, kernel, mode='same')\n"
        "\n"
        "spectrum = np.fft.rfft(signal_noisy)\n"
        "freqs = np.fft.rfftfreq(n, d=1 / f_sample)\n"
        "power = np.abs(spectrum) ** 2\n"
        "print('signals and spectrum rebuilt.')\n"
    ),
    code_cell(
        "# Object-oriented figure : explicit Figure and 2 Axes stacked vertically.\n"
        "fig, (ax_time, ax_freq) = plt.subplots(\n"
        "    nrows=2, ncols=1,\n"
        "    figsize=(7.0, 5.0),               # 7x5 inches, standard single-column width\n"
        "    constrained_layout=True,          # modern replacement for tight_layout\n"
        ")\n"
        "\n"
        "# --- Top panel : time-domain signal ---\n"
        "ax_time.plot(t, signal_noisy, color='0.75', lw=0.8, label='noisy')\n"
        "ax_time.plot(t, signal_smooth, color='C0', lw=1.5, label='smoothed')\n"
        "ax_time.plot(t, signal_clean,  color='C1', lw=1.2, ls='--', label='clean (truth)')\n"
        "ax_time.set_xlabel('time (s)')\n"
        "ax_time.set_ylabel('amplitude')\n"
        "ax_time.set_title(f'Resonator at {f0} Hz with white noise')\n"
        "ax_time.legend(loc='upper right', framealpha=0.9)\n"
        "ax_time.grid(alpha=0.3)\n"
        "\n"
        "# --- Bottom panel : power spectrum, log scale ---\n"
        "ax_freq.semilogy(freqs, power, color='C2', lw=1.0)\n"
        "ax_freq.axvline(f0, color='C1', ls='--', lw=1.0, label=f'$f_0 = {f0:.1f}$ Hz')\n"
        "ax_freq.set_xlabel('frequency (Hz)')\n"
        "ax_freq.set_ylabel(r'$|X(f)|^2$')\n"
        "ax_freq.set_title('Power spectrum (rfft, log-y)')\n"
        "ax_freq.set_xlim(0, 50)                # focus near the resonance\n"
        "ax_freq.legend(loc='upper right', framealpha=0.9)\n"
        "ax_freq.grid(which='both', alpha=0.3)\n"
        "\n"
        "plt.show()\n"
    ),
    md_cell(
        'Five habits that make a plot publication-ready :\n\n'
        '- **OO API, always** — `fig, ax = plt.subplots(...)` + `ax.plot(...)`, never the hidden-state '
        '`plt.plot(...)` for anything that leaves your laptop\n'
        '- **Units on every axis** — `"time (s)"`, `"frequency (Hz)"`, `r"$|X(f)|^2$"`. A plot without '
        'units is a plot that will be misread\n'
        '- **`constrained_layout=True`** — the modern replacement for `plt.tight_layout()` ; computes '
        'spacing from axis labels and titles, no more clipping\n'
        '- **Log scales where warranted** — `semilogy` for power spectra, `loglog` for scaling laws. '
        'Data spanning several orders of magnitude on a linear axis hides the structure\n'
        '- **Reproducible colors** — the `C0, C1, C2, ...` cycle is colorblind-aware (viridis-like) '
        'since matplotlib 2.0. Avoid raw `"red"`, `"blue"` ; let the cycle manage you\n\n'
        'For export, `fig.savefig("figure.pdf", dpi=300, bbox_inches="tight")`. PDF preserves text and '
        'vectors — infinitely scalable. For raster-only venues, `savefig("figure.png", dpi=300)` is the '
        'minimum. Never `dpi=72`.\n'
    ),
]


# ---------------- Application ---------------- #

def apply_section(nb_path: Path, cells: list, label: str) -> str:
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        return f"{label}: unchanged"
    pos = find_key_takeaways_pos(nb)
    if pos < 0:
        return f"{label}: key-takeaways anchor not found, SKIPPED"
    for i, nc in enumerate(cells):
        nb.cells.insert(pos + i, nc)
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    return f"{label}: inserted {len(cells)} cells at pos {pos}"


def main() -> int:
    print(apply_section(ROOT / "lectures" / "10-numpy-1.ipynb",    L10_STEM_CELLS, "L10"))
    print(apply_section(ROOT / "lectures" / "11-numpy-2.ipynb",    L11_STEM_CELLS, "L11"))
    print(apply_section(ROOT / "lectures" / "12-matplotlib.ipynb", L12_STEM_CELLS, "L12"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

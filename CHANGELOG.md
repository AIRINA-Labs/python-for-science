# CHANGELOG

Chronique des corrections apportées au cours PyPro-SCiDaS après l'audit profond du 2026-12-08 (`AUDIT.md`).

Format : `## Passe X.Y — Titre (date)` puis table `calepin · cellule · avant → après · raison`.

---

## Passe 3.1 — Correctness (2026-12-08)

**Objectif :** corriger les 🔴 bloquants identifiés en §2.1 de `AUDIT.md` qui tenaient au code source (indépendants d'une ré-exécution kernel).

**Script :** `scripts/apply_passe_3_1_correctness.py` (sentinel `passe-3-1-v2` dans `.ipynb` metadata). Idempotent.

**Backup :** tag `pre-deep-audit-2026-12-08` (pushé sur `origin`).

| Calepin | Cellule | Avant | Après | Raison |
|---|---|---|---|---|
| `lectures/07-functions.ipynb` | 27 (`surfaceVolumeSphere`) | `surf = 4.0 * PI * r**2` | `surf = 4.0 * pi * r**2` | `from math import pi` est importé (minuscule) — `PI` majuscule aurait dû lever `NameError`. Sortie fabriquée dans notebook actuel |
| `lectures/07-functions.ipynb` | 58 (`volumeSphere`) | `return (4 * PI * r**3) / 3` | `return (4 * pi * r**3) / 3` | Même raison |
| `lectures/09-errors-debugging.ipynb` | 31 | `"You can't ....."` | `"You can't divide by zero or use incompatible types!"` | Message tronqué dans `except`, incompréhensible pour le lecteur |
| `lectures/10-numpy-1.ipynb` | 28 | `np.random.seed(0)` + `np.random.randint(10, size=6)` | `rng = np.random.default_rng(0)` + `rng.integers(10, size=6)` | API legacy NumPy. `default_rng` est l'idiome depuis NumPy 1.17 (2019). La cellule 24 utilisait déjà `default_rng(42)` → contradiction intra-notebook |
| `lectures/10-numpy-1.ipynb` | 50 | `np.random.randint(23, size=num_samples)` | `rng.integers(23, size=num_samples)` | Idem |
| `lectures/10-numpy-1.ipynb` | 54 | `mask = (range_arr > 5) * (range_arr < 7.5)` | `mask = (range_arr > 5) & (range_arr < 7.5)` | `*` sur masques booléens = anti-pattern dangereux. `&` est l'opérateur idiomatique (avec parenthèses obligatoires pour la priorité) |
| `lectures/11-numpy-2.ipynb` | 20 (`732c0094`) | `np.random.randint(...)` | `rng.integers(...)` | Même modernisation RNG |
| `lectures/12-matplotlib.ipynb` | 46 | `np.random.randn(100000)` | `rng.standard_normal(100000)` | Legacy RNG sans seed → non reproductible. `default_rng(0)` injecté en tête de cellule |

**Non appliqué dans cette passe (reporté à la ré-exécution kernel neuve) :**
- L05 cell-18 `help(voltage.sort)` : nécessite kernel restart effectif (pas un simple source edit — l'output `NoneType` provient d'un `voltage` réassigné à `None` entre la cellule 15 et la cellule 18)
- L06 cell-11 : sortie stale `"x does not exceed 100"` → sera régénérée par la CI
- L09 cells a1c01f88, 8f085d7c (code commenté avec prints visibles) : patterns regex n'ont rien matché — à inspecter manuellement
- L10 TOC désynchronisé : hors-scope "code correctness", reporté à Passe 3.6 (forme)
- L15 cell 9 `Pandas version: 3.1.1` : nécessite regénération après update des dépendances

**Validation :** CI `execute-notebooks.yml` déclenchée après ce commit — le workflow valide que les cellules modifiées tournent toujours. Les sorties ne sont pas committées par la CI (workflow de validation, pas de régénération).

---

## Passe 3.6 — Forme (2026-12-08)

**Objectif :** corriger les problèmes de forme mécanisables identifiés en §2.2 et §3-7 de `AUDIT.md`. HTML cassé lab-0 (vrai bug de rendu Quarto), PEP 8 L07 (camelCase → snake_case), codecogs supprimés. TOC L11 non traitée : déjà cachée par défaut via `nav.toc-block { display: none }`, Quarto fournit la TOC auto à droite — pas un bug de rendu.

**Script :** `scripts/apply_passe_3_6_form.py` (sentinel `passe-3-6-v1`). Idempotent.

**30 changes sur 2 notebooks.**

| Calepin | Cellules | Avant | Après | Raison |
|---|---|---|---|---|
| `supplements/lab-0.ipynb` | 3 | `<left>` | `<div style="text-align:left">` | `<left>` HTML2 obsolète, jamais standard HTML5 |
| `supplements/lab-0.ipynb` | 6, 49, 50 | `<font color=X>Text</span>` (mismatched tags) | `<span style="color:X">Text</span>` | `<font>` deprecated HTML4 depuis ~2000, retiré HTML5. Les `</span>` fermaient mal l'ouverture `<font>` |
| `supplements/lab-0.ipynb` | 114, 115, 116, 117, 118, 119, 120, 121 | Images via `latex.codecogs.com/svg.latex?...` | Cellules **supprimées** | Service tiers instable (pannes 2023-2024) et redondant avec MathJax natif Quarto qui rend le même LaTeX |
| `lectures/07-functions.ipynb` | 18, 19, 24, 25, 26, 27, 28, 29, 46, 47, 48, 49, 50, 55, 56, 58, 59, 60 | `surfaceVolumeSphere`, `volumeSphere`, `tableMultiplication`, `squareArea`, `myFunction`, `unDict` | `surface_volume_sphere`, `volume_sphere`, `multiplication_table`, `square_area`, `my_function`, `un_dict` | PEP 8 impose `snake_case` pour les fonctions. Les 6 renommages sont propagés à tous les call sites via `\b{nom}\b` |

**Non appliqué dans cette passe :**
- **L11 TOC désynchronisée** : la cellule `nav.toc-block` est cachée par défaut via CSS (`_banners.scss` ligne 217). Quarto fournit la TOC auto dans la right-rail. Pas un bug visible en production — nettoyage source reporté à passe cosmétique future
- **L00 densité emojis** : décision éditoriale (combien d'emojis à retirer par section). À arbitrer manuellement
- **Typographie française** (guillemets « », espaces insécables) : décision éditoriale sur la langue cible du cours

**Validation :** CI `execute-notebooks.yml` à déclencher.

---

## Passe 3.2 — API modernization (2026-12-08)

**Objectif :** corriger les 🟠 APIs obsolètes identifiées en §2.2 de `AUDIT.md`, avec des remplacements text-based conservateurs. Les refactors éditoriaux plus lourds (f-strings vs `.format()`, `pathlib` systématique, OO matplotlib comme principal) restent à faire via édition manuelle ciblée.

**Script :** `scripts/apply_passe_3_2_modernization.py` (sentinel `passe-3-2-v2` dans `.ipynb` metadata). Idempotent.

| Calepin | Cellules | Avant | Après | Raison |
|---|---|---|---|---|
| `lectures/01-intro-python.ipynb` | 7 | `# the result is 1.5 in Python 3.4 // but 1 in 2.7` + `jupyter-contrib-nbextensions` | `# / is true division; // is floor division` + `(deprecated — see Jupyter Lab extensions instead)` | Python 2.7 EOL depuis 2020, nbextensions deprecated depuis JupyterLab 4 |
| `lectures/04-git.ipynb` | 7, 23 | « usually called `master` or `trunk` » + `[master (root-commit) ...]` | « usually called `main` (historically `master`) » + `[main (root-commit) ...]` | `main` par défaut depuis Git 2.28 (2020) et GitHub 2020 — supprime la contradiction interne avec `git init` qui affiche déjà `main` |
| `lectures/10-numpy-1.ipynb` | 9, 25, 36, 64, 75, 83 | `docs.scipy.org/doc/numpy/reference/` | `numpy.org/doc/stable/reference/` | URL canonique NumPy depuis ~2020 |
| `lectures/10-numpy-1.ipynb` | 61 | `print(v.dot(w))` | `print(v @ w)` | Opérateur `@` idiomatique depuis Python 3.5 / NumPy 1.10 (2015) |
| `lectures/11-numpy-2.ipynb` | 44 | `docs.scipy.org/doc/numpy/reference/` | `numpy.org/doc/stable/reference/` | Même raison |
| `lectures/11-numpy-2.ipynb` | 27 | `print(v.dot(w))` | `print(v @ w)` | Même raison |
| `lectures/12-matplotlib.ipynb` | 50, 52 | `cmap=plt.cm.hot` | `cmap=plt.cm.viridis` | `hot` non perceptuellement uniforme ni colorblind-friendly. `viridis` est le default mpl 2.0 depuis 2015, perceptuellement uniforme |
| `supplements/lab-prerequisites.ipynb` | 3, 4, 5 | `Python 3.13` / `python=3.13` | `Python 3.15` / `python=3.15` | Cible du cours = Python 3.15 (sortie 2026-10-09) |

**Non appliqué dans cette passe :**
- L08 cell 16 `@lru_cache(None)` → `@cache` : la mention est dans une cellule markdown (code snippet documentaire), pas dans une cellule code exécutable. Modification markdown reportée à passe forme.
- L11 cell 52 `np.linalg.eig(A)` → `np.linalg.eigh(A)` : pattern automatique trop strict (ne match que si la cellule contient le mot "symmetric" / "hermitian" ou `A.T`). La cellule actuelle ne contient aucun de ces indicateurs. À inspecter manuellement pour décider si la matrice A est bien symétrique et préférer `eigh`.
- `np.dot(x, y)` forme explicite : recherché, aucun match (L10/L11 utilisent uniquement la forme `.dot(y)`).
- Refactors éditoriaux (f-strings corps principal L03, OO matplotlib L12, `pathlib` systématique) : hors scope automatisation, à faire en édition manuelle guidée.

**Validation :** CI `execute-notebooks.yml` à déclencher après commit.

---

## Feature output-hide (2026-12-08)

Toggle show/hide sur chaque cellule `.cell-output` + contrôle global "Show all / Hide all" injecté en tête de chaque leçon.

- `_sass/_code.scss` : `.cell-output-toggle`, `.cell-output-toggle-btn`, `.outputs-control`. CSS pure, pas de pénalité perf.
- `assets/site-include.html::initOutputToggle()` : préférence utilisateur persistée dans `localStorage['pypro-outputs-hidden']`.
- Idempotent : le script ne double pas les boutons si déjà injectés.

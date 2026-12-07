# AUDIT — Cours PyPro-SCiDaS (Python for Scientific Computing & Data Science)

**Date de l'audit :** 2026-12-08
**Auteur du cours :** Yaé Ulrich Gaba, AIRINA Labs
**Cible technique :** Python 3.15 (sortie 2026-10-09), Quarto 1.12, NumPy 2.x, pandas 2.2+, matplotlib 3.9+
**Backup :** tag git `pre-deep-audit-2026-12-08` (pushé sur `origin`)
**Exécution CI :** `execute-notebooks.yml` run 47886905423 — **success** (tous les 24 notebooks tournent). Mais **plusieurs sorties sont incohérentes avec le code**, voir §2.1.

**Méthodologie :** 5 subagents `data-scientist` ont lu les 24 notebooks en parallèle, un par partie du cours. Chaque leçon a été auditée selon la grille demandée (sévérité 🔴/🟠/🟡/⚪, niveau, prérequis, objectifs, durée, points forts, modernisations prioritaires). Les constats cellule-par-cellule sont conservés dans la section détaillée.

**Statut :** audit terminé. **En attente de validation utilisateur avant corrections (Étape 3).**

**Note :** l'ancien `AUDIT.md` (audit site du 2026-12-02) a été archivé sous `AUDIT-site-2026-12-02.md`.

---

## Table des matières

- [1. Synthèse exécutive](#1-synthèse-exécutive)
- [2. Inventaire transverse](#2-inventaire-transverse)
- [3. Partie I — Foundations (L00–L04)](#3-partie-i--foundations-l00l04)
- [4. Partie II — Core Language (L05–L09)](#4-partie-ii--core-language-l05l09)
- [5. Partie III — Scientific Stack (L10–L12)](#5-partie-iii--scientific-stack-l10l12)
- [6. Partie IV — Advanced Python (L13–L17)](#6-partie-iv--advanced-python-l13l17)
- [7. Partie V — Supplements](#7-partie-v--supplements)
- [8. Suggestions non appliquées (décisions utilisateur)](#8-suggestions-non-appliquées-décisions-utilisateur)
- [9. Prochaines étapes](#9-prochaines-étapes)

---

## 1. Synthèse exécutive

### 1.1 Points forts

1. **Architecture pédagogique solide.** Les 5 parties s'enchaînent dans un ordre défendable, les bridges inter-leçons sont soignés et les learn-blocks (WHAT YOU'LL LEARN) donnent un cadre clair en tête de chaque leçon.
2. **Pattern éditorial moderne.** L'infrastructure Quarto est en place (bannières, callouts, TOC, ancres) ; le site est reproductible via CI ; le badge "all outputs are real" fait la promesse de reproductibilité (promesse qu'il faut tenir, cf. §2.1).
3. **Qualité particulière de certaines sections.** L'appendix f-strings de L03, le mnémotechnique "axis=k means the axis that disappears" en L11, la progression broadcasting en trois temps (boucle → tile → direct) en L10, le callout `sys.setrecursionlimit` en L08, Challenge 3 complet — ces passages sont au niveau d'un bon manuel.
4. **Challenge 3 est éditorialement remarquable** — énoncés précis, tiering ⭐/⭐⭐/⭐⭐⭐ cohérent, mapping explicite vers L13/L14/L16, instructions "how to work these" — à répliquer dans C1 et C2.

### 1.2 Faiblesses structurelles

1. **Promesses de reproductibilité partiellement tenues.** Au moins 7 cellules à travers 5 notebooks présentent des sorties qui ne peuvent pas être produites par le code affiché (code commenté avec prints, variable `PI` majuscule alors que `pi` est importé, etc.). Le badge "all outputs are real" est localement mensonger.
2. **Décalage versions annoncées vs versions enseignées.** Cible affichée : Python 3.15. Réalité du contenu : Python 3.8-3.10. Les features 3.10+ (`match/case`, `|` dans les types, `ExceptionGroup`, `functools.cache`, `typing.Self`, dataclass `slots=True`/`kw_only=True`) sont **totalement absentes** du corps du cours.
3. **APIs obsolètes systématiques.** `np.random.seed()`/`randint` legacy (NumPy 1.17 préconise `default_rng` depuis 2019) ; `.format()` enseigné avant les f-strings ; `plt.plot` state-machine comme principal (OO en appendix) ; `os.path` jamais introduit puis déprécié ; `DataFrame.append` dans pandas qui n'est pas corrigé.
4. **Doublons et redondances non résolus.**
   - L01 ↔ L02 : types, opérateurs, méthodes d'exploration (60% de chevauchement).
   - L07 ↔ L08 : `fact`, `fib`, récursion présentés deux fois.
   - L10 ↔ L11 : array math, fancy indexing, broadcasting — dédup antérieure inachevée.
   - L13 ↔ L16 : `@classmethod`, `@staticmethod`, `@property` promis en L13 puis traités en L16.
5. **Pauvreté des exemples STEM.** Pour un cours ciblant des grad students math/physique/ingé/data science, les exemples sont `[1, 2, 3, 4]`, `arange(10)`, `np.sin`, `np.random.randn` — jamais un vrai signal physique, jamais une image, jamais un dataset tabulaire réel, jamais une matrice de Hamilton, jamais un ajustement de moindres carrés sur des données expérimentales.
6. **Lacunes conceptuelles pour un cours Python moderne.**
   - IEEE 754 jamais abordé dans L02 malgré l'introduction de float (erreur STEM majeure).
   - LEGB / `nonlocal` jamais introduits en L07 (scope réduit à global/local).
   - Piège mutable default argument (`def f(x=[])`) jamais mentionné.
   - Copy-on-Write (pandas 2.0+), PyArrow backend jamais dans le corps.
   - Décorateurs utilisés en L08 (`@lru_cache`) avant d'être introduits en L16.
   - Pas de tests unitaires (pytest/doctest) dans L09 ni ailleurs.
7. **Pas d'auto-validation d'exercices.** Aucun exercice ne fournit d'`assert` testable ; les solutions sont du code à lire. Sans `assert`, l'étudiant ne sait pas s'il a juste.
8. **Problèmes éditoriaux / forme.**
   - HTML cassé (`<font color=...>...</span>`, `<left>` déprécié) dans plusieurs notebooks.
   - Noms de variables en français (`voltage`, `courant`, `listch`, `tableMultiplication`) mélangés avec un cours autrement anglophone.
   - PEP 8 violé systématiquement en L07 (camelCase pour les fonctions).
   - Densité d'emojis excessive en L00 (bruit visuel).
   - Typographie française jamais appliquée (guillemets droits, pas d'espaces insécables). Si le cours est en anglais, à assumer explicitement.

### 1.3 Cinq priorités

En ordre décroissant d'impact pour la prochaine passe de corrections (Étape 3) :

| # | Priorité | Impact | Effort |
|---|---|---|---|
| **1** | **Sorties stale / fabriquées** — ré-exécuter avec kernel neuf les 7 cellules identifiées (L05 cell-18, L06 cell-11, L07 `surfaceVolumeSphere` + `volumeSphere`, L09 a1c01f88 + 8f085d7c, L03 File I/O section) et valider que chaque output correspond au code | Honnêteté du badge "all outputs are real" | 1-2h |
| **2** | **Unifier `rng = np.random.default_rng(seed)` dans L10-L12** (mélange legacy/moderne actuellement dans le même notebook, L10 cell 24 ↔ cell 28) | Modernité NumPy, reproductibilité STEM | 30 min |
| **3** | **Finir la dédup L10 ↔ L11 et resynchroniser le TOC L11** (plusieurs cellules L11 reprennent array-math, fancy indexing, broadcasting applications de L10 malgré l'annonce "we do not re-teach them") ; libérer le temps pour `einsum`, erreurs numériques, advanced vs basic indexing | Cohérence, densité pédagogique | 2h |
| **4** | **Supprimer les anti-dépendances** — `git checkout -- data` en L00 (Git enseigné en L04), `@lru_cache` en L08 (décorateurs en L16), containers tease en L02 (manipulés en L05) | Cohérence de progression | 1h |
| **5** | **Introduire les features Python 3.10+ absentes** dans les leçons concernées : `match/case` (L06), `|` dans les types (L07), `functools.cache` (L08), `ExceptionGroup` + `breakpoint()` (L09), dataclass avec `slots`/`kw_only` (L13), `typing.Self` (L13), `Protocol` (L13 ou L16) | Cible Python 3.15 effective | 4-6h |

**Priorités de second rang** (après les 5 ci-dessus) : type hints partout (L02+), piège mutable default + LEGB/`nonlocal` (L07), IEEE 754 (L02), tests unitaires `pytest` (L09), `assert` dans solutions d'exercices, exemples STEM réels par leçon, hiérarchiser `uv` par défaut en lab-prerequisites avec cible Python 3.15.

---

## 2. Inventaire transverse

### 2.1 Bloquants d'exécution ou de contenu (`🔴`)

| Leçon | Cellule | Problème | Action requise |
|---|---|---|---|
| L03 | cell 36-50 (section File I/O) | Aucune sortie dans le `.ipynb` — section non exécutée | Ré-exécuter, valider outputs |
| L05 | cell-18 (`help(voltage.sort)`) | Sortie montre un `NoneType`, pas la docstring de `list.sort` → `voltage` a été écrasé par `None` entre temps | Kernel restart + ré-exécution |
| L06 | cell-11 | Code `x = 65 ; if x > 70:... else: "x does not exceed 70"` — sortie affiche `"x does not exceed 100"` | Ré-exécuter |
| L07 | `surfaceVolumeSphere`, `volumeSphere` | Code utilise `PI` (majuscule) alors que `from math import pi` est importé — devrait lever NameError, mais la sortie affiche un résultat correct | Choisir : renommer `pi` → `PI` localement ou utiliser `pi` partout |
| L07 | cells 34-37 (section packages) | Lève `ModuleNotFoundError: No module named 'monpackage'` ; erreur affichée sans encadrement pédagogique | Soit créer `monpackage/` à côté, soit encadrer "voici ce qui se passe quand un package n'est pas sur `sys.path`" |
| L09 | cell a1c01f88 | Code commenté (else/finally en `#`) mais sortie affiche les prints | Dé-commenter ou ré-exécuter |
| L09 | cell 8f085d7c | Même problème | Dé-commenter |
| L09 | cell 12eb4625 | Message dans except tronqué `"You can't ....."` | Compléter le message |
| L10 | cell 28 (`np.random.seed(0)`) | API legacy à côté de `default_rng(42)` cellule 24 → contradiction intra-notebook | Unifier sur `rng = np.random.default_rng(seed)` |
| L10 | cell 54 (`mask = (range_arr > 5) * (range_arr < 7.5)`) | `*` au lieu de `&` pour combiner masques booléens — anti-pattern dangereux | Remplacer par `&` + note sur priorité d'opérateurs |
| L11 | TOC (cell 74452802) | Référence des sections absentes (migrées vers L10 lors de la dédup) | Resynchroniser TOC |
| L12 | cell 46, 48 | `np.random.randn` legacy + aucun seed → non reproductible | Passer à `rng.standard_normal` avec seed |
| L15 | cell 9 | `Pandas version: 3.1.1` — version qui n'existe pas (pandas 2.2.x en 2026) | Regénérer output OU documenter la version pré-release utilisée |
| L15 | cell 45 (ex 2 solution) | `.apply(lambda g: ...)` déclenche `DeprecationWarning` pandas 2.2+ | Passer à `include_groups=False` ou vectorisation |
| lab-prerequisites | cell 4 | `pip install "<!-- removed: ... -->"` — commentaire HTML résiduel non nettoyé | Supprimer la ligne |
| lab-prerequisites | cell 7 | Lien ZIP malformé (`.git` dans URL) | Corriger URL |

### 2.2 APIs obsolètes à migrer (`🟠`)

| API obsolète | Remplacement moderne | Fichiers affectés |
|---|---|---|
| `np.random.seed(s)` + `np.random.randint/randn/normal` | `rng = np.random.default_rng(s)` + `rng.integers/standard_normal` | L10 (cells 28, 50), L11 (cell 732c0094), L12 (cells 46, 48) |
| `np.int`, `np.float`, `np.bool` | `np.int64`, `float`, `bool` (supprimés depuis NumPy 1.20, 2021) | À vérifier dans tout le corpus |
| `DataFrame.append()` | `pd.concat([df1, df2])` (supprimé pandas 2.0) | L15 à auditer en détail |
| `DataFrame.applymap` | `DataFrame.map` (renommé pandas 2.1) | L15 à auditer |
| `str.format()` enseigné avant f-strings | f-strings par défaut, `.format()` en secondaire | L03 (f-strings en appendix seulement) |
| `plt.plot()` global (state-machine) | `fig, ax = plt.subplots()` (OO) par défaut | L12 corps principal |
| `np.dot(x, y)` | `x @ y` (Python 3.5+, NumPy 1.10+) | L10, L11 |
| `np.linalg.eig` sur matrice symétrique | `np.linalg.eigh` | L11 appendix |
| `plt.cm.hot` (non perceptuellement uniforme) | `viridis`, `plasma`, `inferno`, `cividis` | L12 |
| `plt.tight_layout()` | `constrained_layout=True` (mpl 3.6+) | L12 |
| `time.time()` pour benchmark | `time.perf_counter()` (Python 3.3+) | L16 |
| `requests` seul | Mentionner `httpx` comme alternative async | L17 |
| `pip install virtualenv` | `python -m venv` natif (Python 3.3+) ou `uv venv` | lab-prerequisites |
| conda/miniconda par défaut | `uv` par défaut, conda alternative | lab-prerequisites |
| Python 3.13 cible | **Python 3.15** | lab-prerequisites |
| `functools.lru_cache(maxsize=None)` | `functools.cache` (Python 3.9+) | L08, L16, algorithms-bonus |
| `os.path.join/exists` | `pathlib.Path / Path.exists()` | partout |
| URLs doc NumPy `docs.scipy.org/doc/numpy/` | `numpy.org/doc/stable/` | L10 (cells 9, 25, 36, 64, 75, 83) |
| `jupyter-contrib-nbextensions` | Supprimer (deprecated JupyterLab 4+) | L01 |
| Rodeo, Ninja IDE, LiClipse | VS Code, PyCharm, Spyder, JupyterLab, Positron | L01 |
| `master` comme branche par défaut | `main` (Git 2.28+) | L04 (contradiction interne : narration dit `master`, output dit `main`) |
| `git checkout --` | `git restore` / `git switch` (Git 2.23+) | L04 (titre dit `checkout`, corps utilise `restore`) |
| Codecogs latex.codecogs.com | MathJax natif Quarto | lab-0 (8 cellules à supprimer) |
| `<font color=...>` | `<span style="color:...">` (HTML5) | lab-0 cells 6, 49, 50 |
| `<left>` | `<div style="text-align:left">` | lab-0 cell 3 |

### 2.3 Lacunes conceptuelles majeures pour la cible Python 3.15

| Feature Python 3.X+ | Attendue en | Statut |
|---|---|---|
| f-strings `f"{x=:.4f}"` self-documenting | L03 corps principal | ❌ en appendix |
| Walrus `:=` (3.8) | L06, L14 | ❌ absent |
| `match/case` (3.10) | L06 | ❌ absent |
| `|` types union (3.10) `int | None` | L07 signatures | ❌ absent |
| `list[int]`, `dict[str, X]` natifs (3.9) | L07+ | ❌ absent |
| `functools.cache` (3.9) | L08, L16 | ❌ absent (utilise `lru_cache(None)`) |
| `functools.cached_property` (3.8) | L13, L16 | ❌ absent |
| `breakpoint()` (3.7) | L09 | ❌ absent (enseigne `%debug` Jupyter only) |
| `ExceptionGroup` / `except*` (3.11) | L09 | ❌ absent |
| `raise ... from ...` chaînage | L09 | ❌ absent |
| `typing.Self` (3.11) | L13 | ❌ absent |
| `typing.Protocol` (3.8) | L13 ou L16 | ❌ absent |
| `@dataclass(slots=True, frozen=True, kw_only=True)` | L13 | ❌ en appendix tease uniquement |
| `abc.ABC` + `@abstractmethod` | L13 | ❌ enseigne `raise NotImplementedError` à la place |
| Copy-on-Write pandas (2.0+) | L15 | ❌ non mentionné |
| PyArrow backend (`dtype_backend="pyarrow"`) | L15 | ❌ en appendix |
| `pd.read_csv` avec `dtype`, `parse_dates`, `na_values` | L15 | ❌ CSV lu sans paramètres |
| `pd.to_datetime` + `errors='coerce'` | L15 | ❌ absent |
| `named aggregation` `.agg(new_col=("x", "mean"))` | L15 | ❌ utilise dict imbriqué |
| `itertools` (chain/product/groupby/accumulate/pairwise/batched) | L14 | ❌ absent |
| `yield from` délégation | L14 | ❌ absent |
| `async def`, `async with`, `@asynccontextmanager` | L14/L16/L17 | ❌ absent |
| `pathlib.Path` systématique | partout (L03+) | ⚠️ utilisé parfois mais pas systématiquement |
| IEEE 754 `0.1+0.2 != 0.3` + `math.isclose` | L02 | ❌ absent (grave pour STEM) |
| `np.einsum` | L11 | ❌ absent |
| `np.testing.assert_allclose` | L11 | ❌ absent |
| `httpx` async | L17 | ❌ absent |
| HDF5 (`h5py`), Parquet | L17 | ❌ mentionné sans exemple |
| `requests-cache` / `tenacity` / `urllib3.Retry` | L17 | ❌ absent |
| `pd.json_normalize` | L17 | ❌ utilise `apply(lambda a: a["city"])` |
| `pytest`, `doctest`, `unittest` | L09 | ❌ absent |
| Type hints (partout, dès L02) | tout le cours | ❌ absents, apparaissent timidement en L17 |

### 2.4 Cohérence de progression — ruptures identifiées

| Rupture | Détail |
|---|---|
| L00 → L04 (anti-dépendance) | L00 propose `git checkout -- data` pour restaurer un dossier ; Git est enseigné en L04 |
| L01 → L02 (saut trop faible) | Types/opérateurs/comparaisons déjà en L01, redoublés en L02 avec peu d'ajouts (naming, swap). Dédup nécessaire |
| L02 → L05 (anti-dépendance containers) | L02 introduit `list/tuple/dict/set` dans la table des types puis les redécrit en 2.3.0–2.3.3 sans jamais les manipuler — manipulation promise en L05 |
| L05 → L06 (tuples/sets) | L05 affirme « we will not cover tuple and set » puis L06 utilise du tuple unpacking (`for k, v in dict.items()`) sans transition |
| L07 → L08 (récursion dupliquée) | L07 a une section « Recursive function » avec `fact`/`fib` ; L08 redéfinit `fact`/`fib`. Choisir une seule des deux |
| L08 → L16 (anti-dépendance décorateurs) | L08 utilise `@lru_cache(None)` sans que les décorateurs aient été introduits (ils sont en L16) |
| L08 → L09 (saut brutal) | L08 : L2 (lambda, map). L09 : M1 outillé (`%xmode`, `%pdb`, navigation de pile). Pas de palier |
| L10 → L11 (dédup inachevée) | Array math, fancy indexing, broadcasting applications, reshape grid — toutes dupliquées entre L10 et L11 alors que L11 annonce « we do not re-teach them » |
| L13 → L16 (décorateurs annoncés en L13) | L13 YAML annonce `@property` en objectif, traité en L16. L13 utilise `@classmethod`/`@staticmethod` sans expliquer le sucre syntaxique |
| L14 → L15 (bridge forcé) | « Pandas assume toutes ces briques » — en réalité Pandas assume NumPy (L10/L11), pas les comprehensions/générateurs enseignés en L14 |

### 2.5 Qualité d'exemples STEM (verdict transverse)

**Verdict : faible à moyenne partout, bonne en L11 (linalg) seulement.**

Occasions récurrentes manquées pour un public STEM :
- **Signal** (sin/cos bruité → FFT, filtrage) — relie L10 ndarray à L11 linalg à L12 plot, jamais fait
- **Image** (np.array 3D, canal, slicing par canal, filtre élémentaire) — illustre dtype/shape/slicing/visualization, jamais fait
- **Matrice physique** (Hamilton tight-binding 1D, `eigh`, plot des énergies propres) — pont linalg ↔ physique ↔ plot, jamais fait
- **Dataset tabulaire** (régression moindres carrés, `solve(A.T @ A, A.T @ y)`, plot régression) — jamais fait
- **Calcul numérique** (epsilon machine, catastrophic cancellation, `isclose`, `assert_allclose`) — jamais fait
- **Mesures expérimentales** (lecture d'un fichier de mesures `temperature_log.txt` avec timestamps et floats) — jamais fait en L03

---

## 3. Partie I — Foundations (L00–L04)

### Leçon 00 — The shell (L1)

**Durée estimée :** 2h30–3h · **Cellules :** 0 code, ~72 markdown (bash en blocs fencés)

**Points forts :** tout bash en blocs fencés (CI-safe), progression navigation→manipulation→wildcards→pipes→grep/find correcte, appendix WSL utile, appendix `$PATH`/`.bashrc` crucial pour la suite.

**Modernisations prioritaires :**
1. Restaurer les cellules d'intro tronquées (Examining files, Viewing large files, Command history, Tab completion commencent par "The command above..." sans commande)
2. Fallback offline pour le dataset the-shell (zip bundled)
3. **Supprimer la référence `git checkout -- data`** (anti-dépendance sur L04)
4. 2-3 exercices avec correction testable
5. Réduire densité emojis/dividers

### Leçon 01 — Introduction to Python (L1)

**Durée :** 1h30 · **Points forts :** bridge cell-29 (scope pivot) excellente.

**Modernisations prioritaires :**
1. Supprimer référence Python 2.7 (cell-21)
2. Nettoyer liste IDE (retirer Rodeo, PyDev, Ninja IDE, LiClipse — garder VS Code, PyCharm, Spyder, JupyterLab, Positron)
3. Supprimer mention `jupyter-contrib-nbextensions` (deprecated JupyterLab 4+)
4. Dédupliquer cells 30-31 (structures programmatiques)
5. **Réécrire "Key takeaways"** (cell-32 mentionne NumPy/Matplotlib jamais enseignés dans L01)
6. Ajouter exercice minimal avec correction

### Leçon 02 — Variables, types, and assignment (L1/L2)

**Durée :** 2h · **Points forts :** appendix "Mutability, identity, and aliasing" au bon niveau, PEP 3131 (Unicode identifiers) précisée.

**Modernisations prioritaires :**
1. **Corriger liste 35 keywords** (ajouter `async`, `await` — contradiction visible avec `keyword.kwlist` juste en dessous)
2. **Ajouter IEEE 754 + `math.isclose`** (obligatoire STEM : `0.1 + 0.2 == 0.3` → False)
3. Retirer containers 2.3.0–2.3.3 (doublon L05) ou les manipuler
4. Introduire type hints en passant (`age: int = 25`)
5. Supprimer / dépromouvoir `eval(input())` — anti-pattern
6. Encadrer méthode arithmétique de swap (bug float non mentionné)
7. Fournir corrections d'exercices avec `assert`

### Leçon 03 — Strings and files (L1/L2)

**Durée :** 1h30 · **Points forts :** `pathlib.Path` + `with` dès introduction, appendix f-strings excellent, bridge L03→L04 soignée.

**🔴 Bloquant : cells 36-50 (section File I/O moderne) non exécutées** → badge "all outputs are real" **mensonger**.

**Modernisations prioritaires :**
1. **Exécuter toutes les cellules File I/O** et valider outputs
2. **Remonter f-strings de l'appendix** dans le corps principal (`.format()` reléguée en secondaire)
3. Corriger contradictions cells 19 (33 vs 36 chars) et 23 (commentaire vs sortie)
4. Supprimer section vide "0. introduction"
5. Ajouter exemple STEM concret (lecture `temperature_log.txt`)
6. Ajouter mention encoding UTF-8 vs CP-1252 Windows

### Leçon 04 — Version control with Git (L1/L2)

**Durée :** 2h · **Points forts :** `.gitignore` section parfait pour Python scientifique, section `git revert` bien expliquée, modernisation `git checkout → git restore` adoptée.

**Modernisations prioritaires :**
1. Mettre à jour `master` → `main` dans narration ET outputs simulés (contradiction interne actuelle)
2. **Remonter Branches et Remotes depuis appendix vers le corps** (foundational)
3. Ajouter mini-démo de conflit de merge
4. Ajouter `git stash`
5. Anonymiser email dans output `git log` simulé
6. Mentionner SSH / gh auth pour push vers GitHub

**Cohérence Foundations :**
- L00 → L01 : saut doux OK
- **L01 → L02 : saut trop faible, ~60% de redondance** (types, opérateurs). Dédup nécessaire
- L02 → L03 : OK
- L03 → L04 : OK, bridge bien faite
- **Exemples STEM quasi-absents** pour un cours grad STEM

---

## 4. Partie II — Core Language (L05–L09)

### Leçon 05 — Iterable objects and containers (L1/L2)

**🔴 Bloquant :** cell-18 `help(voltage.sort)` affiche `NoneType` (voltage réassigné à `None` entre temps).

**Modernisations prioritaires :**
1. **Ré-exécuter avec kernel neuf**
2. Ajouter `dict.get`, `dict | dict` (3.9+), `Counter`, `defaultdict` (au moins en note)
3. Retirer phrase "we will not cover tuple and set" (contradiction avec exo 3 qui utilise set)
4. Introduire dict comprehensions et set comprehensions (forward ref L06)
5. Introduire `frozenset` + hashabilité (contrainte clés dict / éléments set)

### Leçon 06 — Flow control and loops (L1/L2)

**🔴 Bloquant :** cell-11 — code dit "70" mais output affiche "100" (stale).

**Modernisations prioritaires :**
1. **Ré-exécuter** cell-11
2. **Ajouter section `match/case`** (Python 3.10+) — omission majeure pour la cible 3.15
3. Ajouter `for...else` / `while...else` (promis par l'intro, jamais livré)
4. Ajouter `enumerate()` (promis en objectifs, absent du notebook)
5. Ajouter dict comprehensions + generator expressions au moins en note

### Leçon 07 — Functions, modules, and packages (L2)

**🔴 Bloquants :**
- `surfaceVolumeSphere` utilise `PI` (majuscule) alors que `from math import pi` est importé — devrait lever `NameError`, mais sortie fabriquée affiche un résultat
- `volumeSphere` : même bug
- Section packages (cells 34-37) lève `ModuleNotFoundError: No module named 'monpackage'` sans encadrement pédagogique

**Modernisations prioritaires :**
1. **Ré-exécuter avec kernel neuf** (sorties fabriquées)
2. Ajouter LEGB + `nonlocal` (scope actuellement réduit à global/local)
3. Ajouter piège **mutable default argument** (`def f(x=[])`) — omission n°1 des cours Python
4. **Ajouter annotations de type partout** (cible Python 3.15)
5. Ajouter `if __name__ == "__main__":` (section modules)
6. Retirer / réduire doublon récursion L07 ↔ L08 (choisir teaser + cours, pas les deux)

### Leçon 08 — Recursion and lambda (L2)

**Points forts :** callout `sys.setrecursionlimit`, exemple "top student by quiz avg" avec `max(key=lambda)`.

**Modernisations prioritaires :**
1. Introduire `@functools.cache` (3.9+) OU déplacer décorateurs en L07 (L08 utilise `@lru_cache` sans introduction)
2. Exécuter version mémoïsée + chronométrer avec `time.perf_counter` (l'intérêt de la mémoïsation est raté)
3. Montrer `RecursionError` sur `fact(2000)`
4. Ajouter diagramme pile d'appels pour `fact(4)`
5. Corriger TOC cassée (ancres `#2-geometric-sequence` avant `#1-fibonacci-sequence`)

### Leçon 09 — Errors and debugging (L2/L3 — saut net)

**🔴 Bloquants :** cells a1c01f88 et 8f085d7c ont code commenté (else/finally en `#`) mais outputs montrent les prints ; cell 12eb4625 a message `"You can't ....."` tronqué.

**Points forts :** section `%xmode` + `%debug` + `%pdb` rare et précieuse.

**Modernisations prioritaires :**
1. **Ré-exécuter** cells a1c01f88 et 8f085d7c
2. Ajouter `breakpoint()`, `logging`, `assert`
3. Ajouter `raise ... from ...`, mention `ExceptionGroup` (3.11+)
4. Compléter message tronqué cell 12eb4625
5. Encadrer `try/except: pass` comme **anti-pattern** (actuellement présenté comme pattern légitime)
6. Mentionner `dict.get()` comme alternative sans exception

**Cohérence Core Language :**
- L05 → L06 : anti-dépendance tuples/sets
- L07 ↔ L08 : récursion en doublon (trancher)
- L08 → L09 : **saut brutal** sans palier
- **Omissions Python 3.10+ systématiques** : `match/case`, `|` types, dict merge `|`, `ExceptionGroup`, `functools.cache`, `breakpoint()`, walrus `:=`, type hints natifs
- **Omissions pédagogiques classiques** : mutable default, LEGB/`nonlocal`, `Counter`/`defaultdict`, `frozenset`, `for...else`, `enumerate`, `pytest`, generator expressions, `if __name__ == "__main__":`
- **4 des 5 notebooks ont des sorties fabriquées** → badge localement mensonger
- **PEP 8 violé** (camelCase L07)

---

## 5. Partie III — Scientific Stack (L10–L12)

### Leçon 10 — NumPy, part 1 (L2/L3)

**🔴 Bloquants :**
- cell 28 : `np.random.seed(0)` + `np.random.randint` legacy, alors que cell 24 utilise `default_rng(42)` → **contradiction intra-notebook**
- cell 54 : `mask = (range_arr > 5) * (range_arr < 7.5)` → `*` au lieu de `&` pour masques booléens, **anti-pattern grave**

**Points forts :** progression broadcasting en 3 temps (boucle → tile → direct), exemple view-vs-copy (cell 39) bien mis en scène.

**Modernisations prioritaires :**
1. **Unifier RNG** sur `rng = np.random.default_rng(seed)` + `rng.integers`/`rng.standard_normal`
2. **Corriger `*` → `&`** avec note sur priorité d'opérateurs
3. URLs vers `numpy.org/doc/stable/` (cells 9, 25, 36, 64, 75, 83)
4. Remplacer AI-slop "Understanding the Code" (cell 20) par exemple STEM
5. Note "int64 vs int32 sur Windows" + note `np.empty` mémoire non initialisée

### Leçon 11 — NumPy, part 2 (L3/M1)

**🔴 Bloquants :**
- cell 732c0094 : `np.random.randint` legacy
- cell 94ce8a72 : échec `Theta(v1)` non annoncé comme attendu → étudiant croit son env cassé
- **TOC désynchronisé** : liste des sections absentes (migrées vers L10)

**Points forts :** appendix `linalg` (`solve` > `inv`), agrégations axis avec mnémotechnique "axis=k means the axis that disappears".

**Pédagogie — DÉDUP L10/L11 INACHEVÉE :**

| Contenu | Cellule L10 | Cellule L11 dupliquée |
|---|---|---|
| Fancy indexing | 46-48 | 5033a815, e2302a22, bbbb5187 |
| Masques booléens | 50-55 | 732c0094, 95a4cadd, 1512bbe9, 19b1916c, 8175d237 |
| Array math (`x+y`, `np.add`) | 59 | 0b5f5284, ae6a3eb6 |
| `v.dot(w)` | 61 | b8b6fe77 |
| Reshape `(3,3)` grid 1-9 | 43 | e6c46f52 |
| Broadcasting applications | 85 | 156d7c8a |

L11 annonce "we do not re-teach them" **puis les ré-enseigne 3 cellules plus loin**.

**Modernisations prioritaires :**
1. **Finir la dédup** : supprimer les 6 cellules listées, remplacer par un cas étude (système 3×3 avec `solve`, produit tensoriel via `einsum`)
2. Unifier RNG + annoncer échec `Theta(v1)` + synchroniser TOC
3. **Promouvoir `@`** comme idiome principal, `np.dot` en note historique. Idem `eigh` pour symétriques (`eig` sur matrice symétrique = fausse pratique)
4. **Section numérique** : eps, `isclose`, `assert_allclose`, catastrophic cancellation
5. Introduire `einsum` (trace, produit matriciel)

### Leçon 12 — Matplotlib (L2/L3)

**🔴 Bloquants :**
- **Enseigne state-machine comme principal** (70% des cells 17-50), OO en appendix → **à inverser**
- cell 46, 48 : `np.random.randn` legacy sans seed → non reproductible
- cells 22, 25, 27, 29, 32 : 5× `plt.savefig("./sine_cosine.pdf")` écrasant le même fichier

**Points forts :** appendix state-machine vs OO clair, section ticks LaTeX ($-\pi$, $-\pi/2$), appendix grouped bar chart avec `yerr` + unités.

**Modernisations prioritaires :**
1. **Retourner le cours** : OO d'entrée (`fig, ax = plt.subplots()`), state-machine en appendix "code legacy"
2. **Colormaps perceptuellement uniformes** : `plt.cm.hot` → `plt.cm.viridis` (default mpl 2.0 depuis 2015)
3. **RNG moderne + seed** en tête
4. **Un exemple avec données réelles** (CSV simple température/signal/capteur)
5. Convention publication : `savefig(..., dpi=300, bbox_inches='tight')` une seule fois ; `constrained_layout=True` à la création ; supprimer les 5 savefig dupliqués

**Cohérence Scientific Stack :**
- Dédup L10/L11 inachevée (priorité absolue)
- Legacy RNG mélangé avec moderne dans le même notebook L10
- L12 enseigne state-machine comme principal puis contredit en appendix
- Colormaps `hot` obsolètes depuis 2015
- **Pauvreté exemples STEM** : signal, image, matrice physique, régression — jamais fait. Pour un public grad math/physique/data, c'est la faiblesse #1

---

## 6. Partie IV — Advanced Python (L13–L17)

### Leçon 13 — OOP (L3)

**Points forts :** progression procédural → OOP, exemple `Vector` (`__add__`, `__mul__`, `__eq__`, `__abs__`), preview iterator protocol → pont vers L14.

**Modernisations prioritaires :**
1. **Introduire `@dataclass(slots=True, frozen=True, kw_only=True)`** en section 3 ou 4 (pas en appendice tease)
2. Ajouter `abc.ABC` + `@abstractmethod` (actuellement `raise NotImplementedError`) et `typing.Protocol`
3. **Type hints partout** : `def __init__(self, name: str, age: int, major: str) -> None:`
4. Remplacer `MathUtils.circle_area` par cas canonique classmethod : `Point.from_polar(r, theta)`
5. Corriger `Vector.__eq__` (retourner `NotImplemented` si `not isinstance`) + ajouter `__hash__`

### Leçon 14 — Comprehensions and Generators (L3)

**Points forts :** démo mémoire liste vs generator frappante (ratio 4000x), Fibonacci infini.

**Modernisations prioritaires :**
1. **Ajouter section `itertools`** (chain, product, groupby, accumulate, pairwise 3.10+, batched 3.12+) — absence injustifiable pour grad STEM
2. Introduire **walrus `:=`** avec exemple filter-and-transform
3. Ajouter **`yield from`** avec délégation (parcours d'arbre)
4. Mesurer temps en plus de mémoire (éviter la conclusion "generator = toujours mieux")
5. Teaser async generators → pont vers L17

### Leçon 15 — Pandas (L3/M1)

**🔴 Bloquants :**
- cell-9 affiche `Pandas version: 3.1.1` (version qui n'existe pas)
- cell-16 `df.dtypes` affiche `str` au lieu de `object`/`string[pyarrow]`
- cell-45 ex 2 : `.apply(lambda g: ...)` déclenche DeprecationWarning pandas 2.2+

**Points forts :** section Missing data solide, diagrammes merge avec orphelin, section 10 bout-en-bout.

**Modernisations prioritaires :**
1. Mettre à jour version pandas cell-9 ou regénérer
2. **Intégrer Copy-on-Write en section 1** (pas appendice)
3. Section "lecture robuste d'un CSV" : `dtype`, `parse_dates`, `na_values`, `dtype_backend="pyarrow"`
4. Introduire `pd.to_datetime` et dtype `category`
5. Remplacer `apply(lambda x: ...)` par vectorisation / `pd.cut` / `np.where`
6. **Compléter solution exercice 4** (actuellement vide)

### Leçon 16 — Decorators and Context Managers (L3/M1)

**Points forts :** progression functions-as-objects → closures → décorateur manuel → sucre `@` → paramétré, exemple `Temperature`, stacking décorateurs.

**Modernisations prioritaires :**
1. Ajouter `functools.cache` (3.9+) et `functools.cached_property` (3.8+)
2. **Remplacer exemples `DatabaseConnection`/`Timer` par context managers scientifiques réels** : `np.errstate(divide='ignore')`, `torch.no_grad()`, `warnings.catch_warnings()`, `plt.rc_context()`
3. Ajouter `ExitStack` pour composer dynamiquement
4. Teaser `async with` → pont L17
5. Expliciter piège "décorateur sur méthode" (`self` dans `args[0]`)

### Leçon 17 — Data Formats and APIs (L3/M1)

**🔴 Bloquants :**
- cell-ce11cc91 : URL fictive `api.example.com` → cellule échoue à l'exécution
- Secrets dans notebooks : mention `.env` mais pas de **rappel outputs** (si API echo token, reste dans `.ipynb`) → ajouter `nbstripout`

**Points forts :** `fetch_json` helper défensif, appendix rate-limit avec `Retry-After`, capstone finale avec pointeurs.

**Modernisations prioritaires :**
1. **Mentionner `httpx`** (bloc comparatif sync vs async)
2. **`pathlib.Path` systématique** (remplacer `open(string_path)`)
3. **Mini-section formats binaires scientifiques** : Parquet (pandas), HDF5 (h5py), Zarr
4. **Promouvoir streaming** (`stream=True`, `iter_content`) hors solution d'exercice vers vraie section
5. Introduire `requests.Session`, User-Agent, `tenacity`, `pd.json_normalize`

**Cohérence Advanced Python :**
- L14 interrompt la chaîne "patterns Python avancés" (mieux placée avant L13 ou après L16)
- `@classmethod`/`@staticmethod` enseignés sans décorateurs expliqués en L13, redoublés en L16 — trancher
- `@property` annoncé en objectifs L13, traité en L16 — incohérence
- Pandas (L15) utilise OOP implicitement sans faire le lien avec L13 — opportunité manquée
- Pandas 3.1.1 affiché contredit la cible 2.2+
- Type hints absents L13-L16, timides L17 — incohérence
- Executed-badge violé localement (L14 cell-31 commentée, L17 cell-ce11cc91 auth, L17 cell-471ae366)
- **Aucun exercice testable avec `assert`**

---

## 7. Partie V — Supplements

### lab-prerequisites (L1 / setup)

**🔴 Bloquants :**
- Python **3.13** annoncé (cours vise **3.15**)
- URL ZIP malformée (`.git` dans URL)
- cell-4 ligne résiduelle `pip install "<!-- removed: ... -->"`

**Modernisations prioritaires :**
1. **`uv` par défaut**, conda alternative
2. **Cible Python 3.15 partout**
3. **Ajouter cellule de vérification** d'installation (`python -c "import numpy, pandas; print(...)"`)
4. Supprimer TensorFlow + procédure Apple Silicon 2021 obsolètes
5. Ajouter Linux + VSCode + extensions comme IDE recommandé
6. Nettoyer le commentaire HTML résiduel

### lab-0 (Markdown + Notebook basics, L1)

**🔴 Bloquants :**
- `<left>` → HTML2 obsolète
- cells 6, 49, 50 : `<font color=...>...</span>` pattern cassé (ouverture `<font>` fermée par `</span>`) dans toutes les "Colors"
- chemins images non vérifiés

**Points forts :** section TeX solide (fractions, racines, intégrales, matrices, vecteurs, EDO).

**Modernisations prioritaires :**
1. Réécrire balises `<font color>` → `<span style="color">`
2. **Ajouter section Magic Commands** (`%timeit`, `%%time`, `%matplotlib inline`, `%%writefile`, `%load_ext autoreload`, `%debug`)
3. **Ajouter section Export** (nbconvert, Quarto)
4. Supprimer 8 cellules codecogs (redondant avec MathJax)
5. Mettre à jour JupyterLab 4.x, corriger "Mac OSX" → macOS, corriger contradiction cells 30-31

### challenge-1 (beginner, L1)

**🔴 Badge "all outputs are real" trompeur** (pas de cellules exécutées).

**Modernisations prioritaires :**
1. Supprimer badge
2. Fournir asserts par exercice OU consigne explicite format énoncé/solution/tests
3. Ajouter mapping leçons : #1-#18 ↔ L02-L05, #19-#31 ↔ L06, #32-#45 ↔ L07-L08
4. Ajouter 3-4 exos sur dictionnaires et sets (gap identifié)
5. Fournir table ICAO en code

### challenge-2 (intermediate, L2)

**Points forts :** table L1/L2/L3 avec temps estimés (à répliquer dans C1 et C3), honnêteté mis-tiering Q1-Q8.

**Modernisations prioritaires :**
1. Ajouter 3-4 exos : récursion, exceptions (try/except + custom), f-strings/format, unpacking
2. Préciser types attendus (str vs int) dans Q4/Q22/Q25
3. Q21 (password) : indiquer "`re` ou boucle, les deux acceptables"
4. Supprimer badge
5. Compacter format (virer `---\n---` doublés)

### challenge-3 (Advanced Python features, M1)

**Points forts :** **le meilleur des trois Challenges** — énoncés précis, tiering cohérent, mapping vers L13/L14/L16, instructions "How to work these".

**Modernisations prioritaires :**
1. Ajouter 1 exo async (si L18 couvre asyncio)
2. Ajouter 1 exo descriptor OU Protocol
3. Mentionner `@functools.cache` en ex 13
4. Supprimer badge
5. Migrer "How to work these" + mapping leçons en tête de C1 et C2

### algorithms-bonus (classical algorithms, M1)

**Points forts :** choix problèmes classiques formateurs, exemples I/O explicites.

**Modernisations prioritaires :**
1. **Table "Complexité attendue"** en fin, O(·) temps + espace par problème — non négociable M1 STEM
2. Ajouter 2-3 exos tri/recherche manquants (merge, quick, binary search avec `bisect` puis from scratch)
3. Pour chaque DP : exiger top-down avec `@functools.cache` **et** bottom-up, comparer `%timeit`
4. Ajouter 1-2 exos graphes (BFS/DFS, Dijkstra) sinon retirer "graphs" des objectifs
5. Mentionner la stdlib à chaque problème (compare à `sorted()`, `bisect`, etc.)

**Cohérence Supplements :**
- Challenges couvrent L02-L06 (gap dict/set en C1), L07-L08 OK, **L09-L12 gap majeur** (numpy/pandas absents des 3 Challenges — si L11-L12 traitent numpy/pandas, c'est un gap majeur), L13-L14-L16 parfaits (C3), L15 testing absent, L17-L18 absents
- Gradient C1 → C2 → C3 fonctionne (avec caveats honnêtes en tête)
- lab-prerequisites obsolète (3.13 vs 3.15, uv tardif, Apple Silicon 2021)
- lab-0 Markdown/LaTeX OK, workflow Jupyter incomplet (Magic/Introspection/Export manquants)
- algorithms-bonus technique OK mais sous-dimensionné pour promesse "sort/search/DP/graphs"

---

## 8. Suggestions non appliquées (décisions utilisateur)

Les suggestions ci-dessous méritent discussion avant d'être lancées en Étape 3 :

### 8.1 Restructurations possibles

1. **Fusionner L01 et L02 partiellement.** L01 couvre déjà types/opérateurs/comparaisons ; L02 les redouble. Alléger L01 (REPL/Jupyter uniquement) OU raccourcir L02 ?
2. **Déplacer L14 (comprehensions/generators) avant L13 (OOP) OU après L16 ?**
3. **Récursion : L07 ou L08 ?** Actuellement les deux
4. **Décorateurs : L07 ou L08 ou L16 ?** Actuellement en L16 mais utilisés en L08

### 8.2 Nouvelles sections à envisager

1. **Section "numerical errors"** (IEEE 754, catastrophic cancellation, `np.isclose`, `assert_allclose`) — probablement L11 ou mini-leçon L11.5
2. **Section "pytest basics"** en L09 ou L17 — tests unitaires absents du cours
3. **Chapitre "scientific I/O"** (HDF5, Parquet, Zarr) — mentionné L17 sans développement
4. **Supplément Python 3.10+ features** — walrus, match/case, type hints natifs, ExceptionGroup — ou intégrer dans leçons concernées
5. **Challenge-numpy** et **Challenge-testing** séparés pour combler gaps des 3 Challenges actuels

### 8.3 Décisions éditoriales

1. **Langue :** cours en anglais mais commentaires/variables mélangent français. Trancher : anglais pur OU bilingue systématique
2. **PEP 8 strict :** camelCase (L07) ou snake_case ? Imposer snake_case partout
3. **Format exercice :** énoncé-seul (actuel) OU énoncé + cellule code vide + cellule assert ?
4. **Typographie française :** guillemets « », espaces insécables — à appliquer si cours FR, assumer si EN
5. **Densité emojis / bannières CSS :** réduire en L00 ?

### 8.4 Décisions outils

1. **lab-prerequisites :** `uv` par défaut (recommandation) vs conda
2. **IDE recommandé :** VS Code + Jupyter extension OU PyCharm OU les deux ?
3. **Lockfile :** `uv.lock`, `requirements.txt`, `pyproject.toml` ? Recommandation : pyproject.toml + uv.lock
4. **Backend pandas :** NumPy legacy OU PyArrow (`dtype_backend="pyarrow"`) par défaut en L15 ?

---

## 9. Prochaines étapes

### 9.1 Backup et traçabilité (fait)

- ✅ Tag git `pre-deep-audit-2026-12-08` créé et pushé sur `origin`
- ✅ CI `execute-notebooks.yml` exécutée (run 47886905423 — success)
- ✅ Audit documenté dans `AUDIT.md`

### 9.2 En attente de validation utilisateur

**Avant d'enchaîner sur l'Étape 3 (corrections), je demande ta validation sur :**

1. Les **5 priorités** listées en §1.3 (dans cet ordre, ou à réordonner ?)
2. Les **décisions utilisateur** de §8 (restructurations, nouvelles sections, décisions éditoriales, outils)
3. La **cible Python 3.15** : confirmée ? Ou choix pragmatique de Python 3.13 (plus mature en déc. 2026) ?
4. Le **scope** : passe-par-leçon dans l'ordre (L00 → L17 → Supplements), ou passe-par-thème (tous les RNG en un batch, tous les type hints en un batch, etc.) ?

### 9.3 Scope réaliste pour l'Étape 3

Une fois validé, l'Étape 3 sera découpée en 6 passes successives :

- **Passe 3.1 — Correctness** : ré-exécuter les 7 cellules à sorties fabriquées, corriger les 3 RNG incohérents L10-L12, corriger `*` → `&` L10 cell-54, dédup L10 ↔ L11. **1 commit par leçon affectée.**
- **Passe 3.2 — API modernization** : f-strings en L03 corps principal, OO matplotlib en L12 corps principal, `pathlib.Path` systématique, URL numpy, etc.
- **Passe 3.3 — Python 3.10+ features** : `match/case` L06, `|` types L07, `@dataclass(slots/frozen/kw_only)` L13, `functools.cache` L08/L16, `breakpoint()` L09, etc.
- **Passe 3.4 — Pédagogie manquante** : IEEE 754 L02, LEGB/`nonlocal` L07, mutable default L07, `assert`-based solutions pour exercices, mapping leçons pour C1/C2, complexités algorithms-bonus
- **Passe 3.5 — STEM examples** : injecter 1 exemple signal/image/matrice physique/régression par leçon de la Scientific Stack
- **Passe 3.6 — Forme** : HTML cassé lab-0, PEP 8 snake_case L07, typographie décidée, densité emojis L00

Chaque passe suivie d'un **re-render Quarto** + **re-run `execute-notebooks`** + **vérification live**.

**Étape 4 (Quarto polish — YAML raw cells, callouts, `#| label:`, cross-refs) et Étape 5 (site infrastructure — `_quarto.yml` update, requirements.txt verified versions, index.qmd listing) s'enchaîneront ensuite.**

---

**Audit terminé. En attente de ta validation + tes réponses sur §8 et §9.2 avant de lancer l'Étape 3.**

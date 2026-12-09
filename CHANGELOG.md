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

## Session close 2026-12-09

Session de modernisation du contenu close. Tag `post-session-2026-12-09` sur `7414ed1` (origin). 18 passes shippées, 4 fixes visuels, toutes CI vertes, site live propre.

**Bilan :**
- Cible Python 3.15 effective dans le contenu (match/case, walrus, `|` types, `list[int]`, `functools.cache` + `cached_property`, `breakpoint()`, `raise from`, `ExceptionGroup`, `TaskGroup`, `@dataclass(slots/frozen/kw_only)`, `typing.Self` + `Protocol`, `abc.ABC`, itertools modernes incluant `pairwise` 3.10+ et `batched` 3.12+, pandas 2.0+ CoW + PyArrow + named aggregation, async def / await / asynccontextmanager, pytest + doctest)
- Fil narratif STEM L10→L12 (trajectoire projectile → convolution+FFT → publication figure)
- L02 IEEE 754 (lacune "grave pour STEM" du §1.3 de l'audit comblée)
- L07 LEGB + mutable default + modern type hints + PEP 8 snake_case
- L09 breakpoint + raise from + ExceptionGroup + pytest + doctest
- L00 `winget install Git.Git` / `brew install git` / `apt install git-all` / `dnf install git-all` (installation Git couverte)
- 779 emojis décoratifs purgés (whitelist sémantique 💡 ⚠️ 🔬 ✅ ❗ ❌)
- Hide output par défaut sur le site
- 7 callouts Quarto natifs (le design system fancy `banner-*` préservé)
- 4 figures L12 annotées (label + fig-cap + fig-alt)
- pyarrow pinned dans requirements.txt

**4 bugs visuels corrigés (post-user-review) :**
- L04 instructions d'installation Git manquantes
- "Lesson mapping" dédoublé sur challenges (callout title attribut vs H2 inline)
- Deux tables markdown collapsed sur une ligne en L17 (JSON type mapping, "When to use which format")
- h2 auto-counter décoratif qui collait aux titres des sections raw-HTML

**Leçon durable :** `execute-notebooks.yml` (nbconvert) ≠ `publish.yml` (Quarto render). nbconvert ne parse pas les directives Quarto `#|` ni les callouts `:::` — les erreurs YAML / callout / rendu ne surfacent qu'au publish ou en inspection visuelle live. Toujours regarder les DEUX CI, pas juste nbconvert. Documenté dans `~/.claude/projects/C--Users-User-Desktop-CLAUDE-LE-TOUT-Cours-de-python/memory/reference_quarto_content_gotchas.md`.

**Reste ouvert (pas urgent) :** content review manuel navigateur (utilisateur SME, pas scriptable), captions manuelles sur 17 figures L12 déjà alt-taggées, labels `#| label:` pour cross-refs futurs, décisions éditoriales langue / format d'exercices.

---

## Fix batch 2026-12-08 — L04 install, Lesson mapping dédoublé, JSON table collapsed (2026-12-08)

Trois bugs trouvés en inspection visuelle du site. Fix atomique dans un seul script.

**Script :** `scripts/apply_fix_batch_2026_12_08.py` (sentinel `fix-batch-2026-12-08-v1`). Idempotent.

### Fix 1 — L04 instructions d'installation Git manquantes

L04 passait directement de *What is version control?* à `git --help` → `git config` sans jamais couvrir comment installer Git. Un étudiant Windows sans Git préinstallé butait dès la cellule 8.

**3 cellules insérées à pos 8** (avant `## Git --help`) :
- Reflex `git --version` comme entry check
- Installation par OS : Windows (`winget install Git.Git` ou `git-scm.com/download/win` avec Git Bash), macOS (`xcode-select --install` ou `brew install git`), Debian/Ubuntu (`apt install git-all`), Fedora (`dnf install git-all`)
- Vérification post-install (ouvrir **nouveau** terminal) + reflex `git config --global init.defaultBranch main`

### Fix 2 — "Lesson mapping" affiché en double sur challenge-1 et challenge-2

Le callout inséré en Passe 3.4 s'écrivait `::: {.callout-note}\n## Lesson mapping\n\n...` — Quarto rendait "Lesson mapping" **à la fois** dans la barre de titre du callout **et** comme H2 dans le body. Doublon visuel.

**Fix :** promouvoir le titre à l'attribut natif Quarto : `::: {.callout-note title="Lesson mapping"}\n...`. Un seul "Lesson mapping" dans la barre de titre, plus de H2 dans le body. Appliqué à `challenge-1` et `challenge-2`.

Leçon : utiliser systématiquement `title="..."` comme attribut Quarto quand un callout a un titre, jamais un H2/H3 interne.

### Fix 3 — Tableau JSON↔Python type mapping collapsed sur une ligne en L17

La cellule 8 de L17 s'écrivait `**JSON ↔ Python type mapping:**| JSON | Python ||------|--------|| `{}` object | `dict` || ...` — tout concaténé sans newlines. Markdown rendait ça comme un paragraphe avec des pipes, pas comme une table.

**Fix :** réécrit avec newlines explicites entre header, séparateur, et chaque data row. La table rend maintenant correctement.

---

## Étape 4 — Quarto polish (callouts + figs + emoji suite-wide) (2026-12-08)

Trois passes scriptables consolidant l'infrastructure Quarto du site. YAML frontmatter audité : déjà cohérent partout (description + og-image + sentinels), aucune action requise. Labels pour cross-refs non ajoutés : pas de cross-refs existantes dans le texte pour l'instant, à faire au moment où un renvoi sera écrit.

### Passe Quarto 1 — Callouts natifs (sentinel `passe-quarto-callouts-v1`)

**Script :** `scripts/apply_passe_quarto_callouts.py`. Idempotent.

Scope strict : les 7 callouts ad-hoc HTML `<div><strong>💡 Note:</strong><span>...</span></div>` et `<div><strong>🔬 In scientific computing:</strong>...</div>` en L16/L17 convertis en callouts Quarto natifs (`:::{.callout-note}` et `:::{.callout-tip title="In scientific computing"}`).

**Préservé intentionnellement :** les 61 banners `banner-bridge`, `banner-exercise`, `banner-resources`, `banner-real`, `banner-practice`, `banner-objective`, `banner-summary`. C'est le **design system fancy** (14 banner types documentés en memory), pas du HTML brittle à remplacer. Les toucher casserait le langage visuel du site.

- L16 : 3 callouts convertis (Note sur closures, wraps, @property)
- L17 : 4 callouts convertis (Note sur dump/dumps/load/loads, Note sur `newline=''`, Note sur HTTP status codes, Tip "In scientific computing")

### Passe Quarto 2 — fig-alt / fig-cap / label (sentinel `passe-quarto-figs-v1`)

**Script :** `scripts/apply_passe_quarto_figs.py`. Idempotent.

**4 cellules de figures L12 annotées** avec `label` + `fig-cap` + `fig-alt` :

- `fig-3d-surface-sine` : 3D surface $z = \sin(\sqrt{x^2 + y^2})$
- `fig-signal-and-spectrum` : two-panel signal + spectrum (STEM Passe 3.5)
- `fig-grouped-bar-errorbars` : grouped bar chart with error bars
- `fig-pyplot-vs-oo-sine` : pyplot vs OO API comparison

Les 17 cellules L12 qui avaient déjà `fig-alt` ont été laissées — leurs captions nécessitent rédaction manuelle (pas de valeur ajoutée à les générer par script). L10, L11 ne contiennent pas de code `plt.*` — pas de cellules à annoter.

### Passe 3.6ter — Purge emoji étendue (sentinel `passe-3-6ter-v1`)

**Script :** `scripts/apply_passe_3_6ter_emoji_all.py`. Idempotent.

Même règle que Passe 3.6bis (whitelist sémantique `💡 ⚠️ 🔬 ✅ ❗ ❌`), appliquée à L01-L17 + supplements. Mon spot-check initial était incorrect ; l'audit complet a révélé que plusieurs leçons sont denses :

| Notebook | Emojis retirés |
|---|---|
| L02 variables | 85 |
| L01 intro-python | 83 |
| L07 functions | 60 |
| L03 strings-files | 36 |
| L05 containers | 30 |
| L06 flow-control | 26 |
| L15 pandas | 23 |
| L11 numpy-2 | 20 |
| L09 errors | 18 |
| L13 oop | 16 |
| challenge-1 | 65 |
| challenge-2 | 50 |
| challenge-3 | 31 |
| autres | < 15 chacun |

**Total : 576 emojis décoratifs retirés** sur 22 notebooks (L00 déjà fait en Passe 3.6bis = 203). **779 emojis purgés au total.**

### Non appliqué dans Étape 4

- Labels `#| label: fig-*` sur les 17 cellules L12 qui ont déjà fig-alt : pas de cross-refs à destination, pas de valeur ajoutée
- Labels sur cellules non-figure : prématuré (ajouter quand un `@fig-x` sera écrit dans le texte)
- `collapse=true` sur certains callouts pour masquer par défaut : décision éditoriale, à prendre si la densité callout devient gênante
- Conversion des `banner-*` en callouts : rejeté — c'est le design system

---

## Passe 3.6bis — L00 emoji audit (whitelist sémantique) (2026-12-08)

**Objectif :** réduire la densité emoji en L00 (listée en §8.3 d'`AUDIT.md`). Règle appliquée : **whitelist sémantique**. Les emojis qui signalent une catégorie (Note, Warning, In scientific computing, OK, Critical) restent. Tout le reste — décoration en heading, puce décorative — est retiré.

**Script :** `scripts/apply_passe_3_6bis_l00_emoji.py` (sentinel `passe-3-6bis-v1`). Idempotent.

### Mesure

- **Avant** : 233 emojis sur L00, ~5 par cellule. Quasi tous les headings portaient un emoji décoratif (🧾 Summary, 🔩 Key concepts, 🚀 Let's get started, 🧪 Example, 🗺️ Navigation, 🔹 bullet markers)
- **Après** : 30 emojis, tous sémantiques — 💡×16 (Tip/Note), ✅×9 (Done/Validated), ⚠️×4 (Warning), 🔬×1 (In scientific computing)
- **203 emojis décoratifs retirés** sur 34 cellules touchées (87 % de réduction)

### Whitelist conservée

- `💡` Tip, Note, Info
- `⚠️` Warning
- `🔬` In scientific computing
- `✅` Done, Validated
- `❗` Critical
- `❌` Error indicator (symétrique de ✅)

### Règle appliquée

Un emoji gagne sa place quand il signale une **catégorie sémantique** (callout type, statut, pointeur critique). La décoration en body text ou dans un heading d'h2/h3/h4 ne qualifie pas. Clean-up collatéral :
- Double-espaces collapsed après retrait
- `<h2>  Text` → `<h2>Text` (espaces en tête de heading HTML)
- Pas touché aux emojis dans les code cells (shell commands ou output)

**Non appliqué dans cette passe :**
- Autres leçons (L01–L17) : audit émoji non étendu — les leçons techniques sont déjà sobres. À vérifier manuellement si densité détectée
- Typographie française (guillemets « », espaces insécables) : skip. Cours en anglais, incohérence
- Audit densité callout (nombre de banners par leçon) : possiblement à surveiller, pas touché cette passe

---

## Passe 3.5 — STEM examples L10→L12 (fil narratif) (2026-12-08)

**Objectif :** injecter un exemple scientifique canonique dans chaque leçon de la Scientific Stack, en les liant par un **fil narratif unique** : un signal produit en L10 (vectorisation d'une trajectoire + bruit), analysé en L11 (convolution + FFT), rendu publication en L12 (OO API, deux panels, log-y). Trois leçons, un seul objet scientifique.

**Script :** `scripts/apply_passe_3_5_stem.py` (sentinel `passe-3-5-v1`). Idempotent.

**16 cellules insérées sur 3 notebooks**, toutes avant leur `<a id="key-takeaways">`.

### L10 — Vectorizing a projectile trajectory (5 cellules à pos 87)

- Problème : projectile $v_0 = 30$ m/s, $\theta = 45°$, $g = 9.81$, échantillonné sur 1M points
- **Loop version** : Python `for i in range(n): x[i] = ...; y[i] = ...` — slow
- **Vectorized version** : `x = v0 * cos(θ) * t ; y = v0 * sin(θ) * t - 0.5 * g * t**2` — one-liner
- Benchmark `perf_counter` → typiquement 100-1000× speedup, `np.allclose` vérifie identité
- Règle : *if the computation can be expressed as an operation on whole arrays, write it that way. Loops reserved for branching per sample, state-dependent updates, I/O*
- Ajout de bruit d'observation : `rng.normal(0, 0.3, size=...)` → `y_measured`. Check `flags.owndata` pour view-vs-copy, stats résiduel

### L11 — Convolution + FFT sur signal bruité (7 cellules à pos 49)

- Signal : résonateur mécanique $f_0 = 5$ Hz, $f_s = 500$ Hz sur 1 s, bruit blanc $\sigma = 0.6$
- **Convolution** avec noyau gaussien ($\sigma = 5$ samples, normalisation unit-area) via `np.convolve(..., mode="same")`. RMS error pre/post smoothing, speedup imprimé
- **FFT** : `np.fft.rfft` + `np.fft.rfftfreq(n, d=1/f_sample)`. Power spectrum $|X(f)|^2$, peak detection via `.argmax()`, noise floor via `np.median(power)` (résistant aux pics)
- Lecture physique : sinusoïde propre → spike à $f_0$ ; bruit blanc → floor uniforme ; ratio peak/floor = SNR fréquentiel, bien plus généreux que temporel pour signal narrowband

### L12 — Publication-ready two-panel figure (4 cellules à pos 62)

- Rebuilds le signal L11 pour que L12 soit self-contained (notebooks exécutés indépendamment par CI)
- `fig, (ax_time, ax_freq) = plt.subplots(nrows=2, ncols=1, figsize=(7.0, 5.0), constrained_layout=True)`
- Top panel : `signal_noisy` (gris, fin), `signal_smooth` (C0), `signal_clean` dashed (C1), labels/legend/grid
- Bottom panel : `semilogy(freqs, power)`, `axvline(f0, ls="--")`, `set_xlim(0, 50)`, log-y pour voir le floor
- **Cinq habitudes publication-ready** : (1) OO API toujours, (2) units sur chaque axe, (3) `constrained_layout=True`, (4) log scales where warranted, (5) `C0, C1, ...` colorblind cycle
- Export : `savefig("figure.pdf", dpi=300, bbox_inches="tight")` — PDF vectoriel ≻ PNG raster. Jamais `dpi=72`

**Validation locale :** L10 speedup validé, L11 peak frequency recovered à `5.00 Hz` exactement (expected 5 Hz), L12 figure construite sans erreur sur backend Agg.

**Non appliqué :**
- Partage d'état entre notebooks (pickle intermediate, module commun) : rejeté, chaque notebook doit être exécutable indépendamment par CI
- Exemple image / RGB → grayscale : alternative crédible à la time-series mais fil narratif cassé. Skip
- L15 ne reçoit pas de STEM example : L15 déjà consolidé par Passe 3.5' (pandas 2.0+) qui agit comme son exemple canonique (CSV défensif + named agg sont le STEM move en tabular data)

---

## Passe 3.4bis — pytest + doctest en L09 (2026-12-08)

**Objectif :** combler l'omission `pytest` listée en §2.3 d'`AUDIT.md`. L09 enseigne errors + debugging, pytest = next step naturel. Position : fin de L09, après la section ExceptionGroup de Passe 3.3, avant le learn-block de fin.

**Script :** `scripts/apply_passe_pytest_l09.py` (sentinel `passe-pytest-v1`). Idempotent.

**7 cellules insérées en L09 à pos 61** (juste avant le learn-block / transition-bridge de fin).

### Contenu

- **Intro** : debugging catches errors after they bite, tests catch them before. `pytest` + `doctest` couvrent 95 % des besoins d'un scientifique
- **`pytest` basics** : conventions de discovery (`test_*.py`, `test_*`, `Test*`) ; `is_prime(n)` + trois fonctions `test_is_prime_*` avec `assert` standard ; appel direct des tests dans le notebook (pytest les découvrirait automatiquement) ; les PASSED imprimés
- **Quatre idiomes pytest** : plain `assert` (pas de `self.assertEqual` à la `unittest`), `pytest.raises`, `@pytest.mark.parametrize`, fixtures (`tmp_path`, mock HTTP, DB handles). Install `pip install pytest` ou `uv add --dev pytest`, run `pytest -v`
- **`doctest`** : `>>>` lines dans la docstring exécutées comme tests. `factorial(n)` avec 4 exemples (dont un qui raise `ValueError`), `doctest.testmod(verbose=False)` imprime le bilan `attempted / failed`
- **Règle d'arbitrage** : `doctest` quand l'exemple *est* la doc (pure math helpers, teaching code) ; `pytest` pour tout le reste. Pour scientifique : doctest sur helpers, pytest + `pytest.approx` sur pipelines numériques, pytest + `tmp_path` sur code I/O

**Validation locale :** `is_prime` correct sur primes ≤ 32, `doctest.testmod` sur `factorial` : 1 attempted, 0 failed.

**Non appliqué :**
- Retrofit de ~45 exercices existants avec asserts : décision prise de **ne pas faire** (effort haut, payoff bas, frustration potentielle sur bordures et types exacts). Si nécessaire plus tard, c'est une infra (nbgrader / otter-grader) pas des asserts cosmétiques
- Section fixtures plus profonde : à ajouter si une leçon "Testing pipeline" dédiée émerge

---

## Passe 3.5' — Modern pandas 2.0+ en L15 (2026-12-08)

**Objectif :** moderniser L15 avec les trois shifts majeurs de pandas 2.0 (avril 2023) listés en §2.3 d'`AUDIT.md` : Copy-on-Write, PyArrow backend, named aggregation. Plus une discipline défensive sur `read_csv` et `to_datetime`.

**Script :** `scripts/apply_passe_pandas2_l15.py` (sentinel `passe-pandas2-v1`). Idempotent.

**11 cellules insérées en L15 à pos 40** (juste avant Practice exercises).

### Contenu

- **Copy-on-Write** — `pd.set_option("mode.copy_on_write", True)`. Démo : `sub.loc[:, "y"] = 999` sur un slice ne mute pas `df`. Plus de SettingWithCopyWarning, default en pandas 3.0
- **PyArrow backend** — `pd.read_csv(..., dtype_backend="pyarrow")`. Démo comparative : NumPy upcast `int` → `float64` sur une valeur manquante, PyArrow garde `int64[pyarrow]` + sentinel null propre. Fallback si pyarrow absent
- **Defensive `read_csv`** — quatre réflexes : `dtype={col: dtype}` (surtout pour les IDs → `string` pour éviter la perte de zéros préfixes), `parse_dates=[...]` au read, `na_values=[...]` explicite (pandas ne devine pas `"N/A"`, `"missing"`, `"-"`, `"999"`), `pd.to_datetime(..., errors="coerce")` pour que l'input pourri produise `NaT` plutôt qu'un crash
- **Named aggregation** — `.agg(mean_salary=("salary", "mean"), max_salary=("salary", "max"), headcount=("salary", "count"))`. Flat, self-documenting, pas de MultiIndex à reshaper. Idiome depuis 0.25 mais reste le pattern recommandé en 2.0+
- **Synthèse** : les cinq habitudes (CoW-safe slicing, nullable ints via PyArrow, dtype/date/NA explicites au boundary, graceful datetime coercion, flat named aggs) distinguent le code pandas moderne du code blog-2017

**Validation locale :** CoW slice indépendance OK, defensive read_csv dtypes corrects (`string[python]` + `datetime64[ns]`), `to_datetime(errors="coerce")` sur `["2024-03-15", "not-a-date", "2024-13-99", None]` → première valeur parse, trois autres `NaT`, named aggregation produit DataFrame flat attendu.

**Non appliqué dans cette passe :**
- Enable PyArrow backend par défaut dans tout le notebook : trop intrusif, laissé comme opt-in dans la section bonus
- Migration des cellules existantes de L15 vers named aggregation : les démos actuelles utilisent déjà des aggregations simples sans MultiIndex, pas de valeur ajoutée à réécrire
- `pd.read_parquet`, `pd.read_json` avec `dtype_backend="pyarrow"` : pattern identique à read_csv, mention à ajouter si on introduit Parquet en L17

---

## Passe async — asyncio + TaskGroup en L17 (2026-12-08)

**Objectif :** combler l'omission `async def` / `async with` / `@asynccontextmanager` / `asyncio.TaskGroup` listée en §2.3 de `AUDIT.md`. Positionné en L17 (data APIs) juste avant la section exercices, car l'async prend son sens quand les fetches HTTP séquentiels de la section 5 deviennent lents sur 20+ URLs.

**Script :** `scripts/apply_passe_async_l17.py` (sentinel `passe-async-v1`). Idempotent.

**5 cellules insérées en L17 à pos 48** (juste avant `<a id="6-practice-exercises">`).

### Contenu

- **Motivation** : fetches séquentiels bloquent sur I/O, CPU idle 99 % du temps. `asyncio` = un seul thread, mais yield à chaque `await` → overlap d'I/O sans GIL en jeu
- **Démo sequential** : 4 fetches simulés (`asyncio.sleep(d)`) → temps total = somme des delays
- **Démo concurrent** : `asyncio.TaskGroup` (Python 3.11+) avec `tg.create_task(fetch(...))` → temps total = max des delays, speedup imprimé
- **Trois règles** : `async def` ne lance rien, seul `await` ou `asyncio.run` exécute ; `await` seulement dans un `async def` ; mixing blocking sync (`time.sleep`, `requests.get`) tue la boucle ; `TaskGroup` ≻ `gather` pour la structured concurrency (annule en cascade, les erreurs multiples remontent en `ExceptionGroup` — pont vers L09)
- **`async with` + `@asynccontextmanager`** : pattern `api_session(base_url)` avec `aiohttp.ClientSession`, exemple complet en markdown non-exécuté (dépendance absente des requirements)
- **Stack async scientifique** : `httpx` (requests-compatible), `aiofiles`, `asyncpg`, `anyio` ; rappel que async = I/O-bound, pas CPU-bound (pour CPU : `concurrent.futures` / `joblib`)

**Choix technique :** les cellules code utilisent **top-level `await`** (idiome moderne Jupyter / IPython 7+) plutôt que `asyncio.run()` qui échouerait avec "event loop is already running" dans un noyau IPython. Note en commentaire pointant que la version `.py` nécessiterait `asyncio.run(...)`.

**Non appliqué dans cette passe :**
- Teaser `@asynccontextmanager` en L16 : couvert par la cellule markdown L17 — éviter la redondance
- Async generators (`async def` + `yield`) + `async for` : demanderaient un bloc plus substantiel, à ajouter si pass dédiée gens asyncio
- Benchmark `requests` vs `httpx.AsyncClient` sur vraie API : réseau non fiable en CI

---

## Passe 3.3bis — Reliquats Python 3.10+ (2026-12-08)

**Objectif :** finir le périmètre « Python 3.10+ absent » que la Passe 3.3 avait repoussé : `itertools` + `yield from` en L14, `functools.cached_property` en L16.

**Script :** `scripts/apply_passe_3_3bis_itertools_cached.py` (sentinel `passe-3-3bis-v1`). Idempotent.

**12 cellules insérées sur 2 notebooks.**

### L14 — `itertools` essentials + `yield from` (8 cellules à pos 45, avant Key takeaways)

**Sous-section 1 — `itertools` essentials** :

- `chain`, `product`, `groupby`, `accumulate` démontrés sur mini-datasets avec explication quand préférer chacun (`product` quand on écrit une boucle imbriquée, `groupby` sur iterable **déjà trié**, `accumulate` avec op binaire pour running-max / cumprod via `operator.mul`)
- `pairwise` (Python 3.10+) : diffs consécutives, monotone-check
- `batched` (Python 3.12+) : chunks taille fixe, avec recette de fallback utilisant `islice` + walrus pour 3.8–3.11
- Note perf : 5-50× speedup vs naïf Python, $O(1)$ mémoire extra, C-implémenté

**Sous-section 2 — `yield from` delegation** :

- Walk DFS d'arbre `dict`/`list`/leaf : `yield from walk(sub)` au lieu du manuel `for x in sub: yield x`
- Split d'input stream en sous-streams (numbers puis strings)
- Précision PEP 380 : forwarding de `.send()`, propagation d'exceptions, `StopIteration` — pas juste du sucre syntaxique

### L16 — `@functools.cached_property` (4 cellules à pos 60, avant Key takeaways)

- Démo `Dataset.expensive_stat` sur un `list(range(1_000_000))` — première accès chronometré en ms, second accès en µs (dict lookup pur)
- Comparaison avec `@property` (recompute) et `@cache` sur méthode (global, hashable `self` requis)
- Invalidation : `del instance.attrname` + démo stale cached
- Piège `__slots__` : il faut ajouter le nom aux slots pour que le cache puisse s'écrire

**Non appliqué dans cette passe :**
- `itertools.islice`, `combinations`, `permutations`, `takewhile`, `dropwhile` : couverts par le recette batched + implicitement familiers
- `async def` / `async with` / `@asynccontextmanager` en L14/L16/L17 : demande une passe dédiée async
- `functools.wraps` : à vérifier si pas déjà présent en L16 ; probablement déjà introduit quelque part

---

## Passe 3.3 — Python 3.10+ features (2026-12-08)

**Objectif :** combler les lacunes « cible 3.15 vs enseignement 3.8 » identifiées en §2.3 de `AUDIT.md`. 5 nouvelles sections pédagogiques insérées dans les leçons concernées, pas des mutations éparses.

**Script :** `scripts/apply_passe_3_3_python310.py` (sentinel `passe-3-3-v1`). Idempotent via `nb.metadata["pypro_passes"]`.

**23 cellules Python 3.10+ insérées sur 5 notebooks.**

### L06 — `match/case` + walrus `:=` (5 cellules à pos 44, avant Key takeaways)

Nouvelle section « Structural pattern matching — `match/case` (Python 3.10+) » :

- Démo `classify(point)` qui pattern-matche `(0, 0)`, `(0, y)`, `(x, 0)`, `(x, y) if x == y`, `_`
- Les 5 features clés : capture de variables, guard clauses, wildcard `_`, class patterns (dataclasses destructurés par attribut), OR patterns `1 | 2 | 3`
- Quand préférer `match/case` à `if/elif` : dispatch sur structure (shapes, tagged unions, AST walks)

Suivie de « The walrus operator `:=` (Python 3.8+) » : assignment expressions, démo squared-and-filter en un pass, canonical `while (line := next(lines, '')):` loop.

### L07 — Modern type annotations (3 cellules à pos 90, avant Key takeaways)

Nouvelle section « Modern type annotations (Python 3.10+) » avec exemple exécuté :

- `surface_volume_sphere(radius: float) -> tuple[float, float]`
- `find_user(user_id: int, users: dict[int, str]) -> str | None`
- `norm(vec: list[float]) -> float`

Reading guide : `tuple[float, float]` (fixed-length), `dict[int, str]` (3.9+), `str | None` (3.10+ remplace `Optional`), `list[float]`. Rappel : type hints non enforced à runtime — utiliser `mypy`, `pyright`, `ruff check`. Annoter les boundaries, laisser les helpers internes libres.

### L08 — `@functools.cache` + `perf_counter` (4 cellules à pos 27, avant Key takeaways)

Nouvelle section « Memoization done right — `@functools.cache` (Python 3.9+) » :

- Comparaison `fib_naive` vs `@cache fib_cached` sur `n=32` avec `perf_counter`
- Rapport speedup imprimé + `cache_info()`
- Caveats : arguments hashables, `fn.cache_clear()`, `lru_cache(maxsize=N)` pour bornes, `sys.getrecursionlimit()`
- Démo `RecursionError` sur `fact(2000)` + fix `sys.setrecursionlimit(3000)` avec warning stack overflow

Comble l'omission marquée dans l'audit : L08 utilisait `@lru_cache` sans introduction, et ne benchmark-ait jamais la différence.

### L09 — `breakpoint()` + `raise from` + `ExceptionGroup` (5 cellules à pos 56, avant la zone transition-bridge)

Trois sous-sections :

1. **`breakpoint()`** (Python 3.7+) : remplace `import pdb; pdb.set_trace()`. Variables d'env `PYTHONBREAKPOINT=0` (disable) ou `PYTHONBREAKPOINT=ipdb.set_trace` (reroute). Articulation avec Jupyter `%debug` / `%pdb on` (les notebooks gardent leur ergonomie).
2. **`raise ... from ...`** : exemple `ConfigError` encapsulant `KeyError` et `ValueError`, avec `__cause__` imprimé pour montrer la chaîne de causalité.
3. **`ExceptionGroup` + `except*`** (Python 3.11+) : contextualisé via `asyncio.TaskGroup`, bloc `except* ConnectionError as eg` / `except* ValueError as eg`. Pointeur vers L17 (async).

### L13 — Modern dataclass + `typing.Self` + `typing.Protocol` + `abc.ABC` (6 cellules à pos 49, avant Key takeaways)

Deux sous-sections musclées :

1. **`@dataclass(slots=True, frozen=True, kw_only=True)`** avec `Point` :
   - `slots=True` : 20-40 % de mémoire en moins, attribute access plus rapide
   - `frozen=True` : immutable → hashable → usable comme clé de dict (démo cache)
   - `kw_only=True` : prévient les bugs d'ordre d'arguments
   - `from_polar(cls, r, theta) -> Self` : classmethod constructor avec `typing.Self` (3.11+) qui propage le type au subclass

2. **Abstract bases — `abc.ABC` vs `typing.Protocol`** :
   - Nominal (`Shape(ABC)` avec `@abstractmethod`) : TypeError à l'instanciation si incomplete
   - Structural (`SupportsArea(Protocol)`) : duck typing avec teeth, `Circle` matche sans hériter
   - Règle d'arbitrage : nominal pour hiérarchies fermées (ton codebase), structural pour API surfaces (la version Python des interfaces Go)

Remplace le pattern `raise NotImplementedError` précédemment enseigné, et comble les omissions `slots=True`, `frozen=True`, `typing.Self`, `typing.Protocol` listées dans l'audit.

**Non appliqué dans cette passe :**
- `itertools.chain/product/groupby/accumulate/pairwise/batched` en L14 : nouvelle section plus substantielle, mérite son propre pass
- `yield from` délégation en L14 : même raison
- `functools.cached_property` + `Self` en L16 : L16 décorateurs, à articuler avec Passe 3.5
- Copy-on-Write pandas (2.0+) + PyArrow backend en L15 : réservé à Passe 3.5 (Scientific Stack)
- `pathlib.Path` systématique : touche tous les notebooks, à trancher éditorialement (une passe "pathlib-partout" ou acceptation du mix)

---

## Passe 3.4 — Pédagogie manquante (2026-12-08)

**Objectif :** combler les lacunes conceptuelles majeures identifiées en §1.2.6 et §2.3 de `AUDIT.md`. 5 nouvelles sections pédagogiques insérées à des emplacements choisis, pas juste des remplacements.

**Script :** `scripts/apply_passe_3_4_pedagogy.py` (sentinel `passe-3-4-v1`) + `scripts/fix_passe_3_4_legb_position.py` (fix repositionnement, sentinel `passe-3-4-legb-fix-v1`). Idempotent.

**16 cellules pédagogiques insérées sur 5 notebooks.**

### L02 — IEEE 754 (6 cellules insérées à pos 70, avant la section coercion)

Une nouvelle section "Floating-point arithmetic — IEEE 754" couvre :

- `0.1 + 0.2 == 0.3` → `False`, démonstration en code
- Pourquoi : représentation base-2 impossible pour 0.1 et 0.2
- **Règle : ne jamais comparer des floats avec `==`**. Utiliser `math.isclose` pour les scalaires, `numpy.isclose` / `numpy.testing.assert_allclose` pour les arrays
- Pièges associés : catastrophic cancellation ($1 - \cos x$ pour $x$ petit), epsilon machine (`sys.float_info.epsilon`), rounding cumulé (`math.fsum` pour une somme numériquement stable)

Lacune marquée "**grave pour STEM**" dans l'audit — maintenant comblée.

### L07 — Mutable default arguments (5 cellules à pos 32, avant SyntaxError greeting)

Le piège n°1 des cours Python, précédemment absent :

- Démo `def append_to(elem, lst=[])` qui accumule entre appels
- Explication : l'argument par défaut est évalué **une fois** à la définition
- Fix idiomatique : `lst=None` + `if lst is None: lst = []`
- Note sur les défauts immutables (None, numbers, strings, tuples, frozenset) qui sont safe

### L07 — LEGB + nonlocal (3 cellules à pos 87, avant Key takeaways)

La vraie règle de scope moderne, absente du corps :

- Local → Enclosing → Global → Built-in
- Démo exécutée : `outer()` avec `inner_read` (lecture closure), `inner_write` (crée local silencieusement), `inner_nonlocal` (modifie le captured var)
- Conseil éditorial : préférer passer l'état explicitement quand possible ; `global` réservé au module-level cache / config

### C1 — Mapping leçons (1 banner à pos 1)

Callout `{.callout-note}` en tête mappant exercices ↔ leçons :

- #1-#18 ↔ L02-L05 (variables, strings, listes, higher-order)
- #19-#31 ↔ L06 (flow control, boucles, comprehensions)
- #32-#45 ↔ L07-L08 (fonctions, modules, récursion, lambda)

Format d'exercice attendu : énoncé en markdown + solution en code + 2-3 `assert` par exercice.

### C2 — Mapping leçons (1 banner à pos 1)

Même pattern que C1 :

- Q1-Q8 ↔ L05-L07 (data types, fonctions, I/O)
- Q9-Q18 ↔ L07-L09 (fonctions, récursion, erreurs)
- Q19-Q25 ↔ L13-L14 (OOP, comprehensions, generators)

### algorithms-bonus — Table complexités (1 cellule appendée)

Table big-O temps + espace pour les 15 problèmes :

| Problème | Temps | Espace |
|---|---|---|
| Sieve of Eratosthenes | $O(n \log \log n)$ | $O(n)$ |
| Fibonacci memoized | $O(n)$ | $O(n)$ |
| Insertion sort | $O(n^2)$ | $O(1)$ |
| Sudoku backtracking | $O(9^{n^2})$ worst | $O(n^2)$ |
| Knapsack DP | $O(nW)$ | $O(nW)$ |
| TSP bitmask DP | $O(n^2 \cdot 2^n)$ | $O(n \cdot 2^n)$ |
| Word Break DP | $O(n^2)$ | $O(n)$ |

Suivie des **idiomes Python 3.15 recommandés** : `@functools.cache` pour DP top-down, `sympy.sieve` pour primes larges, `itertools.permutations` avant backtracker custom, `heapq` pour priority queues, `collections.deque` pour queues O(1), `bisect` pour binary search. Et incitation à comparer son `%timeit` à la stdlib.

**Non appliqué dans cette passe :**
- `assert`-based solutions dans chaque exercice : trop de touches (~45 exos × 2-3 asserts). Reporté à passe manuelle / co-édition
- `pytest`/`doctest`/`unittest` section en L09 : nécessite plus qu'une insertion (module entier)
- Cross-linking explicite entre leçons (ex. L15 Pandas → rappel L13 OOP sur `__getitem__/__gt__`) : design éditorial à discuter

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

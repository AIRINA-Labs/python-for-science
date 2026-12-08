"""Passe 3.5' — Modern pandas 2.0+ en L15.

Nouvelle section 'Bonus — Modern pandas (2.0+)' inseree juste avant la
section Practice exercises de L15. Comble les lacunes §2.3 d'AUDIT.md :

- Copy-on-Write
- PyArrow backend (dtype_backend="pyarrow")
- pd.read_csv defensif (dtype, parse_dates, na_values)
- pd.to_datetime(errors='coerce')
- Named aggregation .agg(new_col=("col", "mean"))

Idempotent via sentinel `passe-pandas2-v1`.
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

SENTINEL = "passe-pandas2-v1"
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


def find_practice_anchor(nb) -> int:
    for i, c in enumerate(nb.cells):
        if '<a id="11-practice-exercises">' in cell_src(c):
            return i
    return -1


L15_PANDAS2_CELLS = [
    md_cell(
        '<a id="modern-pandas-2"></a>\n\n'
        '## Bonus — Modern pandas (2.0+)\n\n'
        'Pandas 2.0 (April 2023) brought three shifts that change how new code is written : '
        '**Copy-on-Write**, the **PyArrow backend**, and **named aggregation**. '
        'Combined with a handful of defensive habits on I/O, they eliminate the classic '
        'SettingWithCopyWarning, give you proper null-aware integer and string columns, '
        'and make aggregations readable again.\n'
    ),
    md_cell(
        '### Copy-on-Write — no more `SettingWithCopyWarning`\n\n'
        'Before pandas 2.0, `df[df["x"] > 0]["y"] = 1` sometimes modified the original and '
        'sometimes modified a copy — the infamous footgun warning. CoW makes the rule simple : '
        '**every indexing operation returns a logically independent object**. Mutating one never '
        'affects another. Enable it globally in new projects :\n'
    ),
    code_cell(
        "import pandas as pd\n"
        "\n"
        '# Enable CoW for the rest of the session (default in pandas 3.0).\n'
        'pd.set_option("mode.copy_on_write", True)\n'
        "\n"
        'df = pd.DataFrame({"x": [1, 2, 3, 4], "y": [10, 20, 30, 40]})\n'
        "sub = df[df.x > 2]                       # view-looking slice, but independent under CoW\n"
        "sub.loc[:, \"y\"] = 999                    # safe — does not mutate df\n"
        "print('original df unchanged:\\n', df, sep='')\n"
        "print('\\nsub with new values :\\n', sub, sep='')\n"
    ),
    md_cell(
        '### PyArrow backend — null-aware ints and strings\n\n'
        'NumPy-backed columns have a well-known weakness : an `int` column with a single missing '
        'value gets silently upcast to `float64` (so `NaN` can be stored). The PyArrow backend '
        'fixes this with proper nullable types. Pass `dtype_backend="pyarrow"` to any reader, or '
        'convert an existing DataFrame with `.convert_dtypes(dtype_backend="pyarrow")`.\n'
    ),
    code_cell(
        "from io import StringIO\n"
        "\n"
        'csv_text = """id,count,label\n'
        '1,10,alpha\n'
        '2,,beta\n'
        '3,30,gamma\n'
        '"""\n'
        "\n"
        '# Legacy NumPy backend : count becomes float64 because of the missing value\n'
        "df_numpy = pd.read_csv(StringIO(csv_text))\n"
        "print('numpy backend dtypes:')\n"
        "print(df_numpy.dtypes)\n"
        "print()\n"
        "\n"
        '# PyArrow backend : count stays integer with a proper null sentinel\n'
        "try:\n"
        '    df_arrow = pd.read_csv(StringIO(csv_text), dtype_backend="pyarrow")\n'
        "    print('arrow backend dtypes:')\n"
        "    print(df_arrow.dtypes)\n"
        "except ImportError:\n"
        '    print("PyArrow not installed — `pip install pyarrow`")\n'
    ),
    md_cell(
        '### Defensive `read_csv` — specify what you expect\n\n'
        'The audit flagged several notebooks that read CSV with no parameters, letting pandas '
        'infer everything. In scientific pipelines, prefer to **state** your dtypes, your date '
        'columns, and your null markers. This catches schema drift at ingest time rather than '
        'in analysis three cells later.\n'
    ),
    code_cell(
        "from io import StringIO\n"
        "\n"
        'messy_csv = """experiment_id,run_date,temperature_C,ok\n'
        'E-001,2024-03-15,22.5,yes\n'
        'E-002,2024-03-16,N/A,no\n'
        'E-003,2024-03-17,21.8,yes\n'
        'E-004,,missing,no\n'
        '"""\n'
        "\n"
        "df = pd.read_csv(\n"
        "    StringIO(messy_csv),\n"
        "    dtype={\n"
        '        "experiment_id": "string",\n'
        '        "ok": "string",       # convert yes/no to bool downstream\n'
        "    },\n"
        '    parse_dates=["run_date"],\n'
        '    na_values=["N/A", "missing", ""],  # all three become NaT / NaN\n'
        ")\n"
        "print(df)\n"
        "print('\\ndtypes :\\n', df.dtypes, sep='')\n"
        "\n"
        '# Graceful datetime coercion on messy input : "2024-xx-yy" and garbage are both handled.\n'
        'bad_dates = pd.Series(["2024-03-15", "not-a-date", "2024-13-99", None])\n'
        'parsed = pd.to_datetime(bad_dates, errors="coerce")  # garbage -> NaT, no crash\n'
        'print("\\nto_datetime(errors=\'coerce\') :")\n'
        'print(parsed)\n'
    ),
    md_cell(
        'Four reflexes for I/O :\n\n'
        '- `dtype={col: dtype}` : state critical dtypes, especially IDs (keep them `string`, not `int`, '
        'to avoid leading-zero loss and overflow on large ids)\n'
        '- `parse_dates=[...]` + `date_format="ISO8601"` : parse at read time, not downstream\n'
        '- `na_values=[...]` : list every string the upstream uses for missing (`"N/A"`, `"missing"`, '
        '`"-"`, `"999"`, team conventions) — pandas does not guess these\n'
        '- `pd.to_datetime(..., errors="coerce")` : unparseable timestamps become `NaT` instead of '
        'crashing the pipeline. Pair with a dedicated bad-rows report\n'
    ),
    md_cell(
        '### Named aggregation — readable multi-stat `groupby`\n\n'
        'The old `df.groupby("city").agg({"salary": ["mean", "max"]})` returns a MultiIndex that nobody '
        'enjoys reshaping. Named aggregation (pandas 0.25+, still the right idiom in 2.0+) names each '
        'output column explicitly — flat, self-documenting, easy to `.reset_index()`.\n'
    ),
    code_cell(
        "df = pd.DataFrame({\n"
        '    "city": ["NYC", "NYC", "SF", "SF", "NYC", "SF"],\n'
        '    "role": ["eng", "eng", "eng", "pm", "pm", "pm"],\n'
        '    "salary": [120, 135, 150, 110, 115, 125],\n'
        "})\n"
        "\n"
        "# Named aggregation : (source_col, agg_func) tuples, one per output column\n"
        "summary = (\n"
        '    df.groupby(["city", "role"])\n'
        "      .agg(\n"
        '          mean_salary=("salary", "mean"),\n'
        '          max_salary=("salary", "max"),\n'
        '          headcount=("salary", "count"),\n'
        "      )\n"
        "      .reset_index()\n"
        ")\n"
        "print(summary)\n"
    ),
    md_cell(
        'Put together, the 2.0+ idioms give you : CoW-safe slicing, proper nullable ints via PyArrow, '
        'explicit dtype / date / NA handling at the ingest boundary, graceful datetime coercion, and '
        'flat named aggregations. These are the five habits that distinguish modern pandas code from '
        '2017-era blog-post pandas code.\n'
    ),
]


def main() -> int:
    nb_path = ROOT / "lectures" / "15-pandas.ipynb"
    nb = nbformat.read(nb_path, as_version=4)
    if has_sentinel(nb):
        print("L15 pandas2: unchanged")
        return 0
    pos = find_practice_anchor(nb)
    if pos < 0:
        print("L15: '11-practice-exercises' anchor not found, SKIPPED")
        return 1
    for i, nc in enumerate(L15_PANDAS2_CELLS):
        nb.cells.insert(pos + i, nc)
    mark_sentinel(nb)
    nbformat.write(nb, nb_path)
    print(f"L15 pandas2: inserted {len(L15_PANDAS2_CELLS)} cells at pos {pos}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

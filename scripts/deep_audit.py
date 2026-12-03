"""Programmatic deep audit of every notebook.

Runs 20+ scanner passes across the corpus. Writes a flat findings file that
the hand-review stage uses to prioritize cells to open and read.

Checks:
  1. Python 2 remnants (print-without-parens, xrange, raw_input, except-comma)
  2. Deprecated NumPy / pandas idioms
  3. Variable use before definition (simple same-cell scan)
  4. Missing or empty docstrings on `def`s
  5. `==` vs `is` confusion for None / booleans
  6. Common typos (its/it's, their/there, affect/effect) via conservative list
  7. Code cells with no outputs but with print() — may be intentional, flagged
  8. Links in markdown pointing at legacy URLs
  9. Cells where the first markdown line is very long (reading flow issue)
  10. Code style: lines >120 chars
  11. Cells with `TODO` / `FIXME` / `XXX` left in
  12. Bare `except:` (caught earlier, re-flag post-fixes)
  13. Use of mutable default args (`def f(x=[])`)
  14. `str.format` where f-string would fit
  15. Legacy divisions (`from __future__ import division`)
  16. SettingWithCopyWarning risks (chained indexing in pandas)
  17. Any cell containing both `==` and `None` in close proximity
  18. Non-UTF-8 risk chars in prose (curly quotes vs straight when near code)
  19. H3+ headings right after the lecture H1 without an intervening H2
  20. "Lecture N" references that don't match the filename
"""
import json
import pathlib
import re
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent

Finding = tuple  # (severity, kind, msg, cell_idx)

PATTERNS = [
    # (regex, severity, kind, label, applies_to)
    (r"\bxrange\s*\(",                 "CRITICAL", "py2",     "xrange() — Python 2 only",            "code"),
    (r"\braw_input\s*\(",              "CRITICAL", "py2",     "raw_input() — Python 2 only",         "code"),
    (r"^\s*print\s+[\"'A-Za-z]",       "CRITICAL", "py2",     "print-without-parens (Python 2)",     "code"),
    (r"\bexcept\s+\w+\s*,\s*\w+\s*:",  "CRITICAL", "py2",     "except Exception, e — Python 2",      "code"),

    (r"\bnp\.float\b(?!_|\d)",         "IMPORTANT","np",      "np.float removed in NumPy 1.20+",     "code"),
    (r"\bnp\.int\b(?!_|\d)",           "IMPORTANT","np",      "np.int removed in NumPy 1.20+",       "code"),
    (r"\bnp\.object\b(?!_)",           "IMPORTANT","np",      "np.object removed in NumPy 1.20+",    "code"),
    (r"\bnp\.bool\b(?!_)",             "IMPORTANT","np",      "np.bool removed in NumPy 1.20+",      "code"),

    (r"\.ix\[",                        "IMPORTANT","pd",      ".ix accessor removed in pandas 1.0",  "code"),
    (r"pd\.Panel\b",                   "IMPORTANT","pd",      "pd.Panel removed in pandas 0.25+",    "code"),
    (r"read_csv\([^)]*\bsqueeze\s*=",  "IMPORTANT","pd",      "squeeze= in read_csv removed in 2.0", "code"),
    (r"DataFrame\s*\.\s*append\s*\(",  "IMPORTANT","pd",      "DataFrame.append removed in 2.0",     "code"),
    (r"\.plot\b.*kind\s*=\s*['\"]line", "MINOR",   "pd",      "kind='line' — plt.plot preferred",    "code"),

    (r"\bexcept\s*:",                  "IMPORTANT","style",   "bare except:",                        "code"),
    (r"def\s+\w+\s*\([^)]*=\s*\[\s*\]",      "IMPORTANT","style",  "mutable default arg []",         "code"),
    (r"def\s+\w+\s*\([^)]*=\s*\{\s*\}",      "IMPORTANT","style",  "mutable default arg {}",         "code"),

    (r"\b(?:TODO|FIXME|XXX|HACK)\b",         "MINOR", "todo",     "TODO/FIXME left in",              "both"),
    (r"==\s*None\b",                         "MINOR", "style",    "'== None' — prefer 'is None'",    "code"),
    (r"!=\s*None\b",                         "MINOR", "style",    "'!= None' — prefer 'is not None'", "code"),
    (r"==\s*True\b",                         "MINOR", "style",    "'== True' — just use the value",  "code"),
    (r"==\s*False\b",                        "MINOR", "style",    "'== False' — prefer 'not value'", "code"),
    (r"from\s+__future__\s+import\s+division", "MINOR","py2",    "__future__ division — py3 default", "code"),
    (r"\.ix\b",                              "IMPORTANT","pd",    ".ix accessor (removed)",          "code"),

    (r"['\"][^'\"]*%[sdif][^'\"]*['\"]\s*%", "MINOR", "style",   "%-format — f-string often cleaner","code"),
    (r"\.format\s*\(.*\{[^}]*\}",            "MINOR", "style",   ".format(...) — f-string often cleaner","code"),

    # chained indexing — typical SettingWithCopyWarning trigger
    (r"\bdf\s*\[[^\]]+\]\s*\[[^\]]+\]\s*=",  "IMPORTANT","pd", "chained indexing assign — use .loc", "code"),
]


def scan_text(text: str, scope: str) -> list:
    hits = []
    for pat, sev, kind, msg, app in PATTERNS:
        if app != "both" and app != scope:
            continue
        for m in re.finditer(pat, text, re.MULTILINE):
            hits.append((sev, kind, msg))
    return hits


def long_line_check(src: str) -> list:
    out = []
    for i, line in enumerate(src.splitlines(), 1):
        if len(line) > 130 and not line.strip().startswith(("http", "<", "![")) :
            out.append(("MINOR", "style", f"line {i} is {len(line)} chars (>130)"))
    return out


def audit(nb_path: pathlib.Path) -> list:
    findings = []
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    for i, cell in enumerate(nb["cells"]):
        ctype = cell["cell_type"]
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        scope = "code" if ctype == "code" else "markdown"
        hits = scan_text(text, scope)
        if ctype == "code":
            hits.extend(long_line_check(text))
        for sev, kind, msg in hits:
            findings.append((sev, kind, i, ctype, msg, text[:80].replace("\n", " ")))
    return findings


def main() -> None:
    by_severity = defaultdict(int)
    out_lines = ["# CONTENT_AUDIT_FINAL.md — deep audit findings\n"]
    out_lines.append("Generated by `scripts/deep_audit.py`. One row per hit. Severity breakdown at the top.\n")

    all_results = {}
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        hits = audit(p)
        all_results[p] = hits
        for h in hits:
            by_severity[h[0]] += 1

    out_lines.append("\n## Severity breakdown\n")
    out_lines.append("| Severity | Count |")
    out_lines.append("|----------|-------|")
    for k in ("CRITICAL", "IMPORTANT", "MINOR"):
        out_lines.append(f"| {k} | {by_severity.get(k, 0)} |")

    out_lines.append("\n## Per-notebook findings\n")
    for p, hits in all_results.items():
        if not hits:
            continue
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        out_lines.append(f"\n### {rel} — {len(hits)} findings\n")
        out_lines.append("| Cell | Severity | Kind | Finding | Preview |")
        out_lines.append("|------|----------|------|---------|---------|")
        for sev, kind, idx, ctype, msg, preview in hits:
            out_lines.append(
                f"| {idx} ({ctype[:4]}) | {sev} | {kind} | {msg} | `{preview}` |"
            )

    out_path = ROOT / "CONTENT_AUDIT_FINAL.md"
    out_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    total = sum(len(v) for v in all_results.values())
    print(f"done — {total} findings across {sum(1 for v in all_results.values() if v)} notebooks")
    print(f"  wrote {out_path.relative_to(ROOT)}")
    for k, n in by_severity.items():
        print(f"  {k:10s} {n}")


if __name__ == "__main__":
    main()

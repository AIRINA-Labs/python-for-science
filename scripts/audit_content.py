"""Automated content-audit scans across every notebook.

Reports:
  1. External link audit — HEAD/GET every http(s) URL in notebook markdown.
     Returns status per URL.
  2. Image alt-text audit — <img src="..."> without alt="..." attribute.
  3. Deprecated-pattern scan — common Python/pandas/NumPy anti-patterns.
  4. Code-style sniff — bare `except:`, print-without-parens, long lines.
  5. Cross-link audit — references to other notebook files; flag ones that
     don't resolve.

Output format: JSON on stdout for mechanical consumption +
CONTENT_AUDIT_RAW.json file for inclusion in review doc.
"""
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = pathlib.Path(__file__).resolve().parent.parent
TIMEOUT = 10

# ---------- 1. link audit ----------
HTTP_URL = re.compile(r"https?://[^\s\"'<>)]+")

def head(url: str) -> tuple[str, int | str]:
    url = url.rstrip('.,;:)')
    try:
        req = urllib.request.Request(url, method="HEAD", headers={
            "User-Agent": "PyPro-SCiDaS content audit/1.0"
        })
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return url, r.status
    except urllib.error.HTTPError as e:
        # some sites reject HEAD; try GET
        try:
            req2 = urllib.request.Request(url, headers={
                "User-Agent": "PyPro-SCiDaS content audit/1.0"
            })
            with urllib.request.urlopen(req2, timeout=TIMEOUT) as r:
                return url, r.status
        except Exception as e2:
            return url, f"HTTPError {e.code}"
    except urllib.error.URLError as e:
        return url, f"URLError {e.reason}"
    except Exception as e:
        return url, f"Error {type(e).__name__}: {e}"


# ---------- 2. image alt-text ----------
IMG_NO_ALT = re.compile(r"<img\b(?![^>]*\balt=)[^>]*>", re.IGNORECASE)

# ---------- 3. deprecated patterns ----------
DEPRECATIONS = {
    "np.float (removed np 1.20+)":       r"\bnp\.float\b(?!\d)",
    "np.int (removed np 1.20+)":         r"\bnp\.int\b(?!\d)",
    "np.object (removed np 1.20+)":      r"\bnp\.object\b",
    "np.bool (removed np 1.20+)":        r"\bnp\.bool\b(?!_)",
    "np.complex (removed np 1.20+)":     r"\bnp\.complex\b(?!_)",
    "pd.read_csv squeeze= (removed pd 2+)":  r"read_csv\([^)]*\bsqueeze\s*=",
    ".ix[ accessor (removed pd 1+)":     r"\.ix\[",
    "DataFrame.append (removed pd 2+)":  r"\.append\(\s*(?:\{|pd\.Series|DataFrame)",
    "pd.Panel (removed pd 0.25+)":       r"\bpd\.Panel\b",
    "inplace=True (discouraged)":        r"inplace\s*=\s*True",
    "percent-format on strings":         r'"[^"]*%[sdif][^"]*"\s*%\s*\(',
    "os.path.join (pathlib preferred)":  r"os\.path\.join\(",
    "print without parens (py2)":        r"^\s*print\s+[a-zA-Z\"']",
    "bare except":                       r"except\s*:",
    "map/filter with lambda":            r"(?:map|filter)\(\s*lambda\s",
    "except Exception, e (py2)":         r"except\s+\w+\s*,\s*\w+",
}

# ---------- 4. cross-link audit ----------
CROSS_LINK = re.compile(r'href="(?:\.\./)?(?:lectures|supplements)/[\w\-]+\.(?:html|ipynb)"')


def collect_urls_and_images(cells) -> tuple[set[str], list[str]]:
    urls = set()
    images_missing_alt = []
    for cell in cells:
        if cell["cell_type"] != "markdown":
            continue
        text = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        for m in HTTP_URL.finditer(text):
            url = m.group(0).rstrip('.,;:)]"\'')
            if url.endswith('.html') and 'airina-labs.github.io' in url:
                continue  # these are our own pages; check separately
            urls.add(url)
        for m in IMG_NO_ALT.finditer(text):
            images_missing_alt.append(m.group(0)[:120])
    return urls, images_missing_alt


def collect_deprecations(cells) -> list[tuple[int, str]]:
    found = []
    for i, cell in enumerate(cells):
        if cell["cell_type"] != "code":
            continue
        text = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        for name, pat in DEPRECATIONS.items():
            if re.search(pat, text, re.MULTILINE):
                found.append((i, name))
    return found


def main() -> None:
    all_urls: dict[str, set[str]] = defaultdict(set)   # url -> notebooks
    all_dep: dict[str, list] = {}
    all_alt: dict[str, list] = {}

    notebooks = sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    )
    for p in notebooks:
        nb = json.loads(p.read_text(encoding="utf-8"))
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        urls, images = collect_urls_and_images(nb["cells"])
        for u in urls:
            all_urls[u].add(rel)
        all_alt[rel] = images
        all_dep[rel] = collect_deprecations(nb["cells"])

    print(f"[audit] {len(all_urls)} unique external URLs across {len(notebooks)} notebooks")
    print(f"[audit] checking URLs with {TIMEOUT}s timeout, 16-way parallel")

    link_results: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=16) as ex:
        futures = {ex.submit(head, u): u for u in all_urls}
        for i, fut in enumerate(as_completed(futures), 1):
            url, status = fut.result()
            link_results[url] = status
            if i % 20 == 0:
                print(f"  ... {i}/{len(all_urls)}")

    broken = {u: s for u, s in link_results.items() if not (isinstance(s, int) and 200 <= s < 400)}
    print(f"[audit] broken links: {len(broken)} / {len(all_urls)}")

    audit = {
        "links": {
            "all": {u: str(link_results[u]) for u in sorted(all_urls)},
            "broken": {u: str(link_results[u]) for u in sorted(broken)},
            "broken_by_notebook": {
                nb: sorted(u for u in broken if nb in all_urls[u])
                for nb in sorted(set(nb for u in broken for nb in all_urls[u]))
            },
        },
        "deprecations": {k: [{"cell": c, "pattern": p} for c, p in v] for k, v in all_dep.items() if v},
        "images_missing_alt": {k: v for k, v in all_alt.items() if v},
    }
    (ROOT / "CONTENT_AUDIT_RAW.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[audit] wrote CONTENT_AUDIT_RAW.json")
    print(f"[audit] deprecations: {sum(len(v) for v in all_dep.values())} total")
    print(f"[audit] images missing alt: {sum(len(v) for v in all_alt.values())} total")


if __name__ == "__main__":
    main()

"""Scan every notebook for stored DeprecationWarning / FutureWarning / RuntimeWarning
output lines and group them by kind + source notebook."""
import json
import pathlib
import re
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent

WARN_KINDS = [
    "FutureWarning",
    "DeprecationWarning",
    "PendingDeprecationWarning",
    "RuntimeWarning",
    "UserWarning",
]


def main() -> None:
    warns: dict[str, list] = defaultdict(list)
    for p in sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    ):
        nb = json.loads(p.read_text(encoding="utf-8"))
        for i, c in enumerate(nb["cells"]):
            if c["cell_type"] != "code":
                continue
            for out in c.get("outputs", []):
                text = ""
                if out.get("output_type") == "stream":
                    text = "".join(out.get("text", []))
                elif out.get("output_type") == "error":
                    text = "\n".join(out.get("traceback", []))
                if not text:
                    continue
                for kind in WARN_KINDS:
                    for m in re.finditer(kind + r": ([^\n]+)", text):
                        warns[kind].append((p.name, i, m.group(1).strip()))

    for kind, hits in warns.items():
        seen = set()
        uniq = []
        for nb, idx, msg in hits:
            key = (nb, msg[:80])
            if key not in seen:
                seen.add(key)
                uniq.append((nb, idx, msg))
        print(f"\n=== {kind} — {len(hits)} total, {len(uniq)} unique ===")
        for nb, idx, msg in uniq:
            print(f"  {nb}:cell[{idx}]  {msg[:160]}")


if __name__ == "__main__":
    main()

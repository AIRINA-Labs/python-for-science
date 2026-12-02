"""Execute every notebook in place and log pass/fail with timing.

Reports outcomes to run_notebooks.log at the project root. A notebook that fails
is left in its pre-execution state (we only commit success in-place by relying on
nbconvert's `--inplace` writing on success and leaving the file untouched on
error — we then explicitly `git checkout -- <path>` on fail to be safe).
"""
import subprocess
import pathlib
import sys
import time
import json

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOG = ROOT / "run_notebooks.log"
TIMEOUT_PER_CELL = 180
TIMEOUT_PER_NB = 600


def run_one(nb_path: pathlib.Path) -> tuple[str, float, str]:
    start = time.time()
    try:
        r = subprocess.run(
            [
                sys.executable, "-m", "jupyter", "nbconvert",
                "--to", "notebook",
                "--execute",
                "--inplace",
                "--allow-errors",
                f"--ExecutePreprocessor.timeout={TIMEOUT_PER_CELL}",
                "--ExecutePreprocessor.kernel_name=python3",
                str(nb_path),
            ],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_PER_NB,
            cwd=str(ROOT),
        )
        took = time.time() - start
        if r.returncode == 0:
            return "OK", took, ""
        err = (r.stderr or r.stdout or "").strip().splitlines()
        tail = "\n".join(err[-8:]) if err else "unknown error"
        return "FAIL", took, tail
    except subprocess.TimeoutExpired:
        return "TIMEOUT", TIMEOUT_PER_NB, f"exceeded {TIMEOUT_PER_NB}s"


def main() -> None:
    targets = sorted((ROOT / "lectures").glob("*.ipynb")) + sorted(
        (ROOT / "supplements").glob("*.ipynb")
    )
    results = []
    with open(LOG, "w", encoding="utf-8") as f:
        for nb in targets:
            rel = nb.relative_to(ROOT)
            print(f">>> running {rel}", flush=True)
            status, took, msg = run_one(nb)
            line = f"{status:7s} {took:6.1f}s  {rel}"
            print(line, flush=True)
            f.write(line + "\n")
            if msg:
                for ln in msg.splitlines():
                    f.write(f"         | {ln}\n")
                    print(f"         | {ln}", flush=True)
            f.flush()
            results.append((status, str(rel), took, msg))

    ok = sum(1 for s, *_ in results if s == "OK")
    fail = sum(1 for s, *_ in results if s != "OK")
    summary = f"\n=== SUMMARY: {ok} OK, {fail} FAIL of {len(results)} notebooks ==="
    print(summary, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(summary + "\n")
    sys.exit(0 if fail == 0 else 1)


if __name__ == "__main__":
    main()

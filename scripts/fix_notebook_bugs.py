"""Fix notebook bugs surfaced by run_all_notebooks.py.

These bugs exist in the original (pre-migration) notebooks — markdown that got
labelled as code, multi-line code collapsed into one line, missing imports.
Idempotent — safe to re-run.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def patch(nb_path: pathlib.Path, cell_idx: int, patcher) -> bool:
    data = json.loads(nb_path.read_text(encoding="utf-8"))
    cell = data["cells"][cell_idx]
    new_cell = patcher(cell)
    if new_cell is None or new_cell == cell:
        return False
    data["cells"][cell_idx] = new_cell
    nb_path.write_text(
        json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return True


def cell_text(cell) -> str:
    src = cell.get("source", [])
    return "".join(src) if isinstance(src, list) else src


def as_markdown(new_source: str):
    def f(cell):
        return {
            "cell_type": "markdown",
            "metadata": {},
            "source": new_source.splitlines(keepends=True),
        }
    return f


def set_code(new_source: str):
    def f(cell):
        return {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": new_source.splitlines(keepends=True),
        }
    return f


FIXES = [
    # (relative path, cell index, patcher)
    (
        "lectures/10-numpy-1.ipynb", 35,
        as_markdown("You can explicitly specify which data-type you want:\n"),
    ),
    (
        "lectures/12-matplotlib.ipynb", 12,
        set_code(
            "# mandatory/necessary imports\n"
            "import numpy as np\n"
            "import matplotlib\n"
            "import matplotlib.pyplot as plt\n"
            "from mpl_toolkits.mplot3d import Axes3D  # for 3D plotting\n"
        ),
    ),
    (
        "lectures/16-decorators.ipynb", 17,
        set_code(
            "import time\n"
            "\n"
            "def timer(func):\n"
            '    """Minimal timer decorator for the example below. We will refine it in a moment."""\n'
            "    def wrapper(*args, **kwargs):\n"
            "        start = time.time()\n"
            "        result = func(*args, **kwargs)\n"
            '        print(f"{func.__name__} took {time.time() - start:.4f}s")\n'
            "        return result\n"
            "    return wrapper\n"
            "\n"
            "@timer\n"
            "def slow_sum(n):\n"
            '    """Sum numbers from 0 to n-1."""\n'
            "    return sum(range(n))\n"
            "\n"
            "# This is IDENTICAL to writing: slow_sum = timer(slow_sum)\n"
            "result = slow_sum(1_000_000)\n"
            'print(f"Result: {result}")\n'
        ),
    ),
    (
        "lectures/16-decorators.ipynb", 20,
        set_code(
            "from functools import wraps\n"
            "import time\n"
            "\n"
            "def timer(func):\n"
            "    @wraps(func)  # Preserves func.__name__, func.__doc__, etc.\n"
            "    def wrapper(*args, **kwargs):\n"
            "        start = time.time()\n"
            "        result = func(*args, **kwargs)\n"
            "        elapsed = time.time() - start\n"
            '        print(f"{func.__name__} took {elapsed:.4f}s")\n'
            "        return result\n"
            "    return wrapper\n"
            "\n"
            "@timer\n"
            "def slow_sum(n):\n"
            '    """Sum numbers from 0 to n-1."""\n'
            "    return sum(range(n))\n"
            "\n"
            'print(slow_sum.__name__)  # slow_sum (not "wrapper")\n'
            "print(slow_sum.__doc__)   # Sum numbers from 0 to n-1.\n"
        ),
    ),
    (
        "supplements/lab-0.ipynb", 28,
        as_markdown(
            'print("I should be in Markdown mode. Type `M` to change me to '
            'markdown. Then type `shift` + `enter` to see the proper markup")\n'
        ),
    ),
]


def main() -> None:
    touched = 0
    for rel, idx, patcher in FIXES:
        p = ROOT / rel
        if patch(p, idx, patcher):
            print(f"fixed  {rel} cell[{idx}]")
            touched += 1
        else:
            print(f"noop   {rel} cell[{idx}]")
    print(f"done — {touched} cells patched")


if __name__ == "__main__":
    main()

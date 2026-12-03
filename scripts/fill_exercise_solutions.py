"""Fill the four known empty <details> exercise-solution blocks.

Cells located by notebook + cell index (confirmed via inspection). Replaces
the empty block in place with a worked solution.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

EMPTY_DETAILS_RE = re.compile(
    r"<details>\s*<summary>\s*Click to show solution\s*</summary>\s*</details>",
    re.DOTALL,
)

SOLUTIONS = {
    ("lectures/13-oop.ipynb", 45): (
        "<details>\n"
        "<summary>Click to show solution</summary>\n\n"
        "```python\n"
        "import math\n\n"
        "class Shape:\n"
        "    \"\"\"Abstract shape — subclasses must override area().\"\"\"\n"
        "    def area(self):\n"
        "        raise NotImplementedError('Subclasses must implement area()')\n\n"
        "class Square(Shape):\n"
        "    def __init__(self, side):\n"
        "        self.side = side\n"
        "    def area(self):\n"
        "        return self.side ** 2\n\n"
        "class Triangle(Shape):\n"
        "    def __init__(self, base, height):\n"
        "        self.base = base\n"
        "        self.height = height\n"
        "    def area(self):\n"
        "        return 0.5 * self.base * self.height\n\n"
        "class Circle(Shape):\n"
        "    def __init__(self, radius):\n"
        "        self.radius = radius\n"
        "    def area(self):\n"
        "        return math.pi * self.radius ** 2\n\n"
        "def total_area(shapes):\n"
        "    \"\"\"Sum of areas across a list of Shape instances.\"\"\"\n"
        "    return sum(s.area() for s in shapes)\n\n"
        "shapes = [Square(4), Triangle(6, 8), Circle(3)]\n"
        "print(f'Total area: {total_area(shapes):.2f}')  # 56.27\n"
        "```\n\n"
        "</details>"
    ),
    ("lectures/14-comprehensions.ipynb", 41): (
        "<details>\n"
        "<summary>Click to show solution</summary>\n\n"
        "```python\n"
        "matrix = [[1, 2, 3],\n"
        "          [4, 5, 6],\n"
        "          [7, 8, 9]]\n\n"
        "# Transpose with a nested comprehension\n"
        "transposed = [[row[i] for row in matrix] for i in range(len(matrix[0]))]\n"
        "print('Transposed:', transposed)\n\n"
        "# Flatten the transposed matrix\n"
        "flat = [value for row in transposed for value in row]\n"
        "print('Flattened:', flat)\n\n"
        "# One-liner alternative via zip:\n"
        "transposed_zip = list(map(list, zip(*matrix)))\n"
        "print('Transposed (via zip):', transposed_zip)\n"
        "```\n\n"
        "</details>"
    ),
    ("lectures/16-decorators.ipynb", 56): (
        "<details>\n"
        "<summary>Click to show solution</summary>\n\n"
        "```python\n"
        "from contextlib import contextmanager\n\n"
        "@contextmanager\n"
        "def database_connection(url):\n"
        "    \"\"\"Mock context manager — pretends to open and close a DB connection.\"\"\"\n"
        "    print(f'Connecting to {url}...')\n"
        "    conn = {'url': url, 'queries': []}  # stand-in for a real connection\n"
        "    try:\n"
        "        yield conn\n"
        "    finally:\n"
        "        print(f'Closing {url}. {len(conn[\"queries\"])} queries ran.')\n\n"
        "with database_connection('postgres://localhost/mydb') as conn:\n"
        "    conn['queries'].append('SELECT * FROM users')\n"
        "    conn['queries'].append('SELECT * FROM orders')\n"
        "    print(f'Running {len(conn[\"queries\"])} queries...')\n"
        "```\n\n"
        "</details>"
    ),
    ("lectures/17-data-apis.ipynb", 54): (
        "<details>\n"
        "<summary>Click to show solution</summary>\n\n"
        "```python\n"
        "import requests\n"
        "from pathlib import Path\n\n"
        "def download_dataset(url: str, filename: str, chunk_size: int = 8192) -> Path:\n"
        "    \"\"\"Stream `url` into `filename`. Returns the path; raises on HTTP errors.\"\"\"\n"
        "    path = Path(filename)\n"
        "    with requests.get(url, stream=True, timeout=30) as r:\n"
        "        r.raise_for_status()\n"
        "        with path.open('wb') as f:\n"
        "            for chunk in r.iter_content(chunk_size=chunk_size):\n"
        "                f.write(chunk)\n"
        "    return path\n\n"
        "# Example — JSON from the demo API\n"
        "p = download_dataset('https://jsonplaceholder.typicode.com/posts', 'posts.json')\n"
        "print(f'Downloaded {p.stat().st_size} bytes to {p}')\n"
        "p.unlink()  # clean up\n"
        "```\n\n"
        "</details>"
    ),
}


def main() -> None:
    filled = 0
    for (rel, idx), new_details in SOLUTIONS.items():
        path = ROOT / rel
        nb = json.loads(path.read_text(encoding="utf-8"))
        cell = nb["cells"][idx]
        src = cell.get("source", [])
        text = "".join(src) if isinstance(src, list) else src
        if "<details>" not in text:
            print(f"skip   {rel} cell[{idx}]: no <details> block")
            continue
        if EMPTY_DETAILS_RE.search(text):
            new_text = EMPTY_DETAILS_RE.sub(new_details, text, count=1)
            cell["source"] = new_text.splitlines(keepends=True)
            path.write_text(
                json.dumps(nb, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            print(f"filled {rel} cell[{idx}] solution")
            filled += 1
        else:
            print(f"skip   {rel} cell[{idx}]: <details> is not empty (already filled)")
    print(f"done — {filled}/4 solutions filled")


if __name__ == "__main__":
    main()

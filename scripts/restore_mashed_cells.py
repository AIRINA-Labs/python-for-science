"""Restore the mashed code cells in lectures/16 and lectures/17.

Each entry is a hand-reconstructed replacement for a code cell whose
newlines were silently stripped during an earlier format conversion.
Running this script:
  1. Replaces the cell source with the restored code.
  2. Clears the stored outputs + execution_count so nbconvert regenerates
     them on the next execution.

Validated: every replacement parses via ast.parse.
Idempotent via a signature check on the first line.
"""
import ast
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


FIXES: dict[str, dict[int, str]] = {
    "lectures/16-decorators.ipynb": {
        5: '''# Functions can be assigned to variables
def greet(name):
    return f"Hello, {name}!"

say_hello = greet  # No parentheses — we're storing the function itself
print(say_hello("Alice"))
print(type(say_hello))
''',
        7: '''# Functions can be passed as arguments
def apply_twice(func, value):
    """Apply a function twice to a value."""
    return func(func(value))

def add_exclamation(text):
    return text + "!"

print(apply_twice(add_exclamation, "Hello"))
''',
        9: '''# Functions can return other functions (closures)
def make_multiplier(n):
    """Return a function that multiplies by n."""
    def multiplier(x):
        return x * n
    return multiplier

double = make_multiplier(2)
triple = make_multiplier(3)
print(double(5))             # 10
print(triple(5))             # 15
print(double(triple(4)))     # 24
''',
        13: '''import time

# A decorator that measures execution time
def timer(func):
    """Decorator that prints how long a function takes to run."""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"{func.__name__} took {elapsed:.4f} seconds")
        return result
    return wrapper

# Manual decoration
def slow_sum(n):
    return sum(range(n))

slow_sum = timer(slow_sum)  # Wrap the function
slow_sum(1_000_000)
''',
        22: '''from functools import wraps

# 1. A logging decorator
def log_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}({args}, {kwargs})")
        result = func(*args, **kwargs)
        print(f"  -> returned {result}")
        return result
    return wrapper

@log_calls
def add(a, b):
    return a + b

add(3, 5)
add(10, b=20)
''',
        24: '''# 2. A retry decorator (useful for network calls)
import random

def retry(max_attempts=3):
    """Decorator factory — takes parameters and returns a decorator."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"  Attempt {attempt} failed: {e}")
                    if attempt == max_attempts:
                        raise
        return wrapper
    return decorator

@retry(max_attempts=3)
def unreliable_api():
    """Simulates a flaky API call."""
    if random.random() < 0.7:
        raise ConnectionError("Server unreachable")
    return {"status": "ok"}

try:
    result = unreliable_api()
    print(f"Success: {result}")
except ConnectionError:
    print("All attempts failed.")
''',
        26: '''# 3. Built-in: functools.lru_cache for memoization
from functools import lru_cache

@lru_cache(maxsize=128)
def fibonacci(n):
    """Compute the nth Fibonacci number (with caching)."""
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

# Without caching this would be extremely slow for large n
print([fibonacci(i) for i in range(20)])
print(f"Cache info: {fibonacci.cache_info()}")
''',
        29: '''class Temperature:
    """Temperature with automatic Celsius <-> Fahrenheit conversion."""

    def __init__(self, celsius=0):
        self._celsius = celsius

    @property
    def celsius(self):
        """Get the temperature in Celsius."""
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("Temperature below absolute zero!")
        self._celsius = value

    @property
    def fahrenheit(self):
        """Get the temperature in Fahrenheit (read-only)."""
        return self._celsius * 9 / 5 + 32

temp = Temperature(25)
print(f"{temp.celsius} C = {temp.fahrenheit} F")

temp.celsius = 100  # Uses the setter
print(f"{temp.celsius} C = {temp.fahrenheit} F")

try:
    temp.celsius = -300  # Below absolute zero!
except ValueError as e:
    print(f"Error: {e}")
''',
        33: '''# You already know this pattern:
# with open("data.txt", "w") as f:
#     f.write("hello")
# File is automatically closed, even if an error occurs

# What's actually happening behind the scenes?
# 1. f = open("data.txt").__enter__()  <- setup
# 2. ... your code runs ...
# 3. f.__exit__()                       <- cleanup (always runs)

# Let's see it explicitly:
f = open("testfile.txt", "w")
print(f"File closed? {f.closed}")
f.write("test data")
f.close()
print(f"File closed? {f.closed}")
''',
        35: '''# Building a context manager as a class
class Timer:
    """Context manager that measures execution time of a block."""

    def __enter__(self):
        self.start = time.time()
        print("Timer started...")
        return self  # The value bound to 'as' variable

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.elapsed = time.time() - self.start
        print(f"Elapsed: {self.elapsed:.4f} seconds")
        return False  # Don't suppress exceptions

# Usage
with Timer() as t:
    total = sum(range(1_000_000))
    print(f"Sum: {total}")

print(f"Stored elapsed time: {t.elapsed:.4f}s")
''',
        37: '''# Another example: managing a temporary directory
import tempfile, os

class TempDirectory:
    """Context manager that creates and cleans up a temp directory."""

    def __enter__(self):
        self.path = tempfile.mkdtemp()
        print(f"Created temp dir: {self.path}")
        return self.path

    def __exit__(self, exc_type, exc_val, exc_tb):
        import shutil
        shutil.rmtree(self.path)
        print(f"Cleaned up temp dir: {self.path}")
        return False

with TempDirectory() as tmp:
    filepath = os.path.join(tmp, "test.txt")
    with open(filepath, "w") as f:
        f.write("temporary data")
    print(f"File exists: {os.path.exists(filepath)}")

# After the with block, the directory is gone
# print(f"Dir exists: {os.path.exists(tmp)}")  # Would be False
''',
        40: '''from contextlib import contextmanager

@contextmanager
def timer():
    """Measure execution time of a code block."""
    start = time.time()
    print("Timer started...")
    yield  # Control passes to the 'with' block here
    elapsed = time.time() - start
    print(f"Elapsed: {elapsed:.4f} seconds")

with timer():
    total = sum(range(2_000_000))
    print(f"Sum: {total}")
''',
        42: '''@contextmanager
def suppress_errors(*exception_types):
    """Silently ignore specified exceptions."""
    try:
        yield
    except exception_types as e:
        print(f"(Suppressed: {type(e).__name__}: {e})")

with suppress_errors(ZeroDivisionError, ValueError):
    result = 1 / 0
    print("This line won't run")

print("But execution continues here!")

# Python provides this built-in as contextlib.suppress:
from contextlib import suppress
with suppress(FileNotFoundError):
    os.remove("nonexistent_file.txt")
print("No crash!")
''',
        44: '''from functools import wraps

def bold(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return f"<b>{func(*args, **kwargs)}</b>"
    return wrapper

def italic(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return f"<i>{func(*args, **kwargs)}</i>"
    return wrapper

@bold       # Applied second (outer layer)
@italic     # Applied first (inner layer)
def greet(name):
    return f"Hello, {name}!"

# Equivalent to: greet = bold(italic(greet))
print(greet("Alice"))  # <b><i>Hello, Alice!</i></b>
''',
    },
    "lectures/17-data-apis.ipynb": {
        7: '''import json

# Python dict -> JSON string
data = {
    "name": "Alice",
    "age": 28,
    "languages": ["Python", "R", "Julia"],
    "is_student": False,
    "address": {
        "city": "Dakar",
        "country": "Senegal"
    }
}

json_string = json.dumps(data, indent=2)
print(json_string)
print(f"\\nType: {type(json_string)}")  # str
''',
        9: '''# JSON string -> Python dict
parsed = json.loads(json_string)
print(f"Name: {parsed['name']}")
print(f"First language: {parsed['languages'][0]}")
print(f"City: {parsed['address']['city']}")
print(f"Type: {type(parsed)}")  # dict
''',
        11: '''# Reading and writing JSON files
import os

# Write to file
with open("sample_data.json", "w") as f:
    json.dump(data, f, indent=2)
print("Written: sample_data.json")

# Read from file
with open("sample_data.json", "r") as f:
    loaded = json.load(f)
print(f"Loaded: {loaded['name']} from {loaded['address']['city']}")

# Clean up
os.remove("sample_data.json")
''',
        14: '''# Handling special cases: dates, sets, custom objects
from datetime import datetime

class DateEncoder(json.JSONEncoder):
    """Custom encoder that handles datetime objects."""
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

event = {
    "name": "Python Workshop",
    "date": datetime(2025, 11, 15, 14, 30),
    "tags": ["python", "data-science"]
}
print(json.dumps(event, cls=DateEncoder, indent=2))
''',
        17: '''import csv, os

# Writing CSV
students = [
    {"name": "Alice", "age": 22, "grade": "A"},
    {"name": "Bob", "age": 24, "grade": "B+"},
    {"name": "Charlie", "age": 21, "grade": "A-"},
    {"name": "Diana", "age": 23, "grade": "B"},
]

with open("students.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "age", "grade"])
    writer.writeheader()
    writer.writerows(students)
print("Written: students.csv")
''',
        19: '''# Reading CSV
with open("students.csv", "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        print(f"{row['name']:>10} | Age {row['age']} | Grade: {row['grade']}")
''',
        21: '''# Reading with the basic csv.reader (returns lists)
with open("students.csv", "r") as f:
    reader = csv.reader(f)
    header = next(reader)  # Skip header row
    print(f"Columns: {header}")
    for row in reader:
        print(row)

os.remove("students.csv")
''',
        25: '''# YAML example (requires: pip install pyyaml)
import yaml

config_yaml = """
# Database settings
database:
  host: localhost
  port: 5432
  name: myapp_db

# Feature flags
features:
  dark_mode: true
  beta_users:
    - alice
    - bob
"""

config = yaml.safe_load(config_yaml)
print(f"DB Host: {config['database']['host']}")
print(f"Beta users: {config['features']['beta_users']}")
print(f"Type: {type(config)}")  # dict
''',
        27: '''# TOML — Python 3.11+ has it built in!
# For older Python: pip install tomli
try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:
    import tomli as tomllib  # pip install tomli

# TOML is great for project configs (like pyproject.toml)
toml_string = """
[project]
name = "my-app"
version = "1.0.0"
description = "A cool Python app"

[project.dependencies]
numpy = ">=1.24"
pandas = ">=2.0"

[tool.pytest]
testpaths = ["tests"]
"""

# Parse TOML string
import io
config = tomllib.load(io.BytesIO(toml_string.encode()))
print(f"Project: {config['project']['name']} v{config['project']['version']}")
print(f"Dependencies: {config['project']['dependencies']}")
''',
        32: '''# Install if needed: pip install requests
import requests

# GET request — fetch data from a free public API
response = requests.get("https://jsonplaceholder.typicode.com/users/1")
print(f"Status code: {response.status_code}")  # 200 = success
print(f"Content type: {response.headers['content-type']}")

# Parse the JSON response
user = response.json()  # Automatically converts JSON -> dict
print(f"\\nUser: {user['name']}")
print(f"Email: {user['email']}")
print(f"City: {user['address']['city']}")
''',
        34: '''# Fetching a list of items
response = requests.get("https://jsonplaceholder.typicode.com/posts", params={"userId": 1})
posts = response.json()
print(f"User 1 has {len(posts)} posts:\\n")
for post in posts[:3]:
    print(f"  [{post['id']}] {post['title'][:50]}...")
''',
        37: '''# Robust API calls with error handling
def fetch_json(url, params=None):
    """Fetch JSON from a URL with error handling."""
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()  # Raises HTTPError for 4xx/5xx
        return response.json()
    except requests.exceptions.Timeout:
        print("Request timed out!")
    except requests.exceptions.HTTPError as e:
        print(f"HTTP error: {e}")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    return None

# Test with valid and invalid URLs
data = fetch_json("https://jsonplaceholder.typicode.com/todos/1")
if data:
    print(f"Todo: {data['title']} (completed: {data['completed']})")

fetch_json("https://jsonplaceholder.typicode.com/invalid_endpoint")
''',
        40: '''import pandas as pd

# Fetch all todos from the API
todos = fetch_json("https://jsonplaceholder.typicode.com/todos")
if todos:
    # Convert to DataFrame
    df = pd.DataFrame(todos)
    print(f"Shape: {df.shape}")
    print(f"\\nFirst 5 rows:")
    print(df.head())

    print(f"\\n--- Completion rate by user ---")
    summary = df.groupby("userId")["completed"].agg(["sum", "count"])
    summary["completion_rate"] = (summary["sum"] / summary["count"] * 100).round(1)
    summary.columns = ["Completed", "Total", "Rate (%)"]
    print(summary)
''',
        42: '''# Fetching multiple pages of data
all_comments = []
for post_id in range(1, 6):  # First 5 posts
    comments = fetch_json(
        "https://jsonplaceholder.typicode.com/comments",
        params={"postId": post_id}
    )
    if comments:
        all_comments.extend(comments)

df_comments = pd.DataFrame(all_comments)
print(f"Fetched {len(df_comments)} comments across 5 posts")
print(f"\\nAverage comments per post: {len(df_comments) / 5:.0f}")

print(f"\\nSample email domains:")
df_comments["domain"] = df_comments["email"].str.split("@").str[1]
print(df_comments["domain"].value_counts().head())
''',
    },
}


def apply_fixes() -> int:
    total = 0
    for rel, cell_map in FIXES.items():
        if not cell_map:
            continue
        path = ROOT / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        changed = False
        for idx, new_src in cell_map.items():
            if idx >= len(data["cells"]):
                continue
            cell = data["cells"][idx]
            if cell["cell_type"] != "code":
                continue
            current = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
            if current.strip() == new_src.strip():
                continue  # idempotent
            # validate the replacement parses
            try:
                ast.parse(new_src)
            except SyntaxError as e:
                raise SystemExit(f"replacement for {rel} cell[{idx}] does not parse: {e}")
            cell["source"] = new_src.splitlines(keepends=True)
            cell["outputs"] = []
            cell["execution_count"] = None
            changed = True
            total += 1
            print(f"restored {rel} cell[{idx}]")
        if changed:
            path.write_text(
                json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
    return total


if __name__ == "__main__":
    n = apply_fixes()
    print(f"done — {n} cells restored")

"""Quick pre-class check for the Lab 7 student package."""
from pathlib import Path
import sys

required = ["pandas", "numpy", "sklearn", "matplotlib"]
missing = []
for name in required:
    try:
        __import__(name)
    except ImportError:
        missing.append(name)

dataset = Path("data/raw/IMDB Dataset.csv")
print(f"Python: {sys.version.split()[0]}")
print(f"Dataset: {'found' if dataset.is_file() else 'MISSING'}")
print(f"Packages: {'OK' if not missing else 'missing ' + ', '.join(missing)}")
if missing or not dataset.is_file():
    raise SystemExit(1)
print("Pre-lab check passed. Run the full test suite next.")

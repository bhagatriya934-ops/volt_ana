
from pathlib import Path

# Locate the raw data folder
DATA_FOLDER = Path("data/raw")

# Find all files
files = list(DATA_FOLDER.iterdir())

print("DATASET INVENTORY")
print("-" * 50)

for file in files:
    if file.is_file():
        size_mb = file.stat().st_size / (1024 * 1024)

        print(f"File: {file.name}")
        print(f"Size: {size_mb:.2f} MB")
        print("-" * 50)

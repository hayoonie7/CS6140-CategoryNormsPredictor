
from pathlib import Path
import pandas as pd
import re

ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    ROOT / "data" / "raw" / "banks_connell"
    / "Referential version_Item level data.csv"
)

OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "banks_connell_cleaned.csv"

# Load original dataset
df = pd.read_csv(INPUT_PATH)

original_rows = len(df)

# Preserve original category and answer values
df["category_original"] = df["category"]
df["answer_original"] = df["category.member"]

# Normalize category names and answers
def normalize_text(value):
    if pd.isna(value):
        return value

    value = str(value).lower().strip()
    value = value.replace("’", "'")
    value = re.sub(r"\s+", " ", value)

    return value

df["category_clean"] = df["category"].apply(normalize_text)
df["answer_clean"] = df["category.member"].apply(normalize_text)

# Add unique row identifier
df.insert(
    0,
    "row_id",
    range(1, len(df) + 1)
)

# Check missing values
missing_before = df.isnull().sum()

# Check duplicate category-answer pairs
duplicate_pairs = df.duplicated(
    subset=["category_clean", "answer_clean"],
    keep=False
)

# Save cleaned dataset
df.to_csv(OUTPUT_PATH, index=False)

# Print cleaning report
print("\nCLEANING REPORT")
print("Original rows:", original_rows)
print("Cleaned rows:", len(df))
print("Rows removed:", original_rows - len(df))

print("\nUnique original answers:",
      df["answer_original"].nunique())

print("Unique normalized answers:",
      df["answer_clean"].nunique())

print("\nDuplicate category-answer pairs:",
      duplicate_pairs.sum())

print("\nMissing values:")
print(missing_before.to_string())

print("\nSaved cleaned dataset:")
print(OUTPUT_PATH)

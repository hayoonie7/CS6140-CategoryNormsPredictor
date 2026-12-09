
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    ROOT / "data" / "raw" / "banks_connell"
    / "Referential version_Item level data.csv"
)

PROCESSED_PATH = ROOT / "data" / "processed"

df = pd.read_csv(DATA_PATH)

print("\n1. DATASET OVERVIEW")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\n2. COLUMN NAMES AND DATA TYPES")
print(df.dtypes.to_string())

print("\n3. MISSING VALUES")
print(df.isnull().sum().to_string())

print("\n4. DUPLICATE ROWS")
print(df.duplicated().sum())

print("\n5. UNIQUE CATEGORIES")
print("Count:", df["category"].nunique())

print("\n6. SAMPLE ROWS")
print(df.head(10).to_string(index=False))

print("\n7. UNIQUE ANSWER COUNT")
print("Unique answers:", df["category.member"].nunique())

print("\n8. PROCESSED FOLDER")
PROCESSED_PATH.mkdir(parents=True, exist_ok=True)

for file in sorted(PROCESSED_PATH.glob("*")):
    print(file.name)

print("\nInspection completed.")

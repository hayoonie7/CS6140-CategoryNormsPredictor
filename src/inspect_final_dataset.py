from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "data" / "processed" / "banks_connell_with_text_features.csv"

df = pd.read_csv(INPUT_PATH)

print("\nFINAL DATASET SHAPE")
print(df.shape)

print("\nALL COLUMNS")
for column in df.columns:
    print(column)

print("\nMISSING VALUES")
print(df.isna().sum().to_string())

print("\nDUPLICATE CATEGORY-ANSWER PAIRS")
duplicates = df.duplicated(
    subset=["category_clean", "answer_clean"],
    keep=False
)
print("Rows involved:", duplicates.sum())

print("\nTARGET CANDIDATE: prod.freq")
print(df["prod.freq"].describe())

print("\nUNIQUE CATEGORIES:", df["category_clean"].nunique())
print("UNIQUE ANSWERS:", df["answer_clean"].nunique())
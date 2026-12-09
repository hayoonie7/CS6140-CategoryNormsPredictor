
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    ROOT / "data" / "processed"
    / "banks_connell_cleaned.csv"
)

df = pd.read_csv(INPUT_PATH)

# Find duplicate category-answer pairs
duplicates = df[
    df.duplicated(
        subset=["category_clean", "answer_clean"],
        keep=False
    )
].sort_values(["category_clean", "answer_clean"])

print("\n1. DUPLICATE CATEGORY-ANSWER PAIRS")

if duplicates.empty:
    print("No duplicates found.")
else:
    print(
        duplicates[
            [
                "row_id",
                "category_original",
                "answer_original",
                "category_clean",
                "answer_clean",
                "prod.freq"
            ]
        ].to_string(index=False)
    )

# Find different original answers that normalize to the same answer
variations = (
    df.groupby("answer_clean")["answer_original"]
    .nunique()
)

collision_answers = variations[variations > 1].index

collisions = df[
    df["answer_clean"].isin(collision_answers)
].sort_values("answer_clean")

print("\n2. ANSWER NORMALIZATION VARIATIONS")

if collisions.empty:
    print("No normalization variations found.")
else:
    print(
        collisions[
            [
                "category_original",
                "answer_original",
                "answer_clean"
            ]
        ].drop_duplicates().to_string(index=False)
    )

print("\n3. SUMMARY")
print("Duplicate rows flagged:", len(duplicates))
print("Distinct normalized answer collisions:", len(collision_answers))

print("\n4. ORIGINAL SOURCE RECORDS")

original_path = (
    ROOT / "data" / "raw" / "banks_connell"
    / "Referential version_Item level data.csv"
)

original = pd.read_csv(original_path)

print(
    original[
        (original["category.member"].str.strip().str.lower()
         == "right-angled triangle")
    ].to_string(index=True)
)

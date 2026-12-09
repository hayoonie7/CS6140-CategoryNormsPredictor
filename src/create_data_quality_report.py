
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    ROOT / "data" / "processed"
    / "banks_connell_cleaned.csv"
)

OUTPUT_PATH = (
    ROOT / "data" / "processed"
    / "data_quality_report.csv"
)

df = pd.read_csv(INPUT_PATH)

issues = []

# Find repeated category-answer pairs
duplicates = df[
    df.duplicated(
        subset=["category_clean", "answer_clean"],
        keep=False
    )
]

for _, row in duplicates.iterrows():
    issues.append({
        "issue_type": "repeated_category_answer",
        "category": row["category_original"],
        "answer": row["answer_original"],
        "row_id": row["row_id"],
        "details": (
            "Repeated category-answer pair. "
            "Preserved pending source investigation."
        )
    })

# Record missing domain
missing_domain = df[df["domain"].isna()]

for _, row in missing_domain.iterrows():
    issues.append({
        "issue_type": "missing_domain",
        "category": row["category_original"],
        "answer": row["answer_original"],
        "row_id": row["row_id"],
        "details": "Domain is missing in the source dataset."
    })

# Record missing feature values by column
feature_columns = [
    "typicality",
    "wordfreq.SUBTLEXUK",
    "word.length",
    "AoA.Kuperman",
    "concreteness.Brysbaert",
    "mean.RT"
]

for column in feature_columns:
    count = df[column].isna().sum()

    issues.append({
        "issue_type": "missing_feature_values",
        "category": "",
        "answer": "",
        "row_id": "",
        "details": f"{column}: {count} missing values"
    })

report = pd.DataFrame(issues)
report.to_csv(OUTPUT_PATH, index=False)

print("\nDATA QUALITY REPORT")
print("Issues recorded:", len(report))
print(report["issue_type"].value_counts().to_string())

print("\nSaved:", OUTPUT_PATH)

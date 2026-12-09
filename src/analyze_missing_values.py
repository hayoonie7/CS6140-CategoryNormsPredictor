
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    ROOT / "data" / "processed"
    / "banks_connell_cleaned.csv"
)

OUTPUT_DIR = ROOT / "data" / "processed"

df = pd.read_csv(INPUT_PATH)

# Lexical features to investigate
feature_columns = [
    "typicality",
    "wordfreq.SUBTLEXUK",
    "word.length",
    "AoA.Kuperman",
    "concreteness.Brysbaert"
]

print("\n1. MISSING VALUES BY FEATURE")

missing_summary = pd.DataFrame({
    "missing_count": df[feature_columns].isna().sum(),
    "missing_percentage": (
        df[feature_columns].isna().mean() * 100
    ).round(2)
})

print(missing_summary.to_string())

# Check complete lexical feature availability
df["all_lexical_features_available"] = (
    df[feature_columns].notna().all(axis=1)
)

complete_count = df["all_lexical_features_available"].sum()

print("\n2. COMPLETE LEXICAL FEATURE ROWS")
print("Complete rows:", complete_count)
print("Incomplete rows:", len(df) - complete_count)
print(
    "Complete percentage:",
    round(complete_count / len(df) * 100, 2)
)

# Compare missingness with production frequency
df["rarity_group"] = pd.cut(
    df["prod.freq"],
    bins=[0, 1, 3, 10, float("inf")],
    labels=[
        "Very rare (1)",
        "Rare (2-3)",
        "Moderate (4-10)",
        "Common (11+)"
    ]
)

print("\n3. MISSINGNESS BY ANSWER FREQUENCY")

for column in feature_columns:
    print(f"\nFeature: {column}")

    summary = df.groupby(
        "rarity_group",
        observed=False
    )[column].apply(
        lambda values: round(values.isna().mean() * 100, 2)
    )

    print(summary.to_string())

# Save detailed missingness report
missing_summary.to_csv(
    OUTPUT_DIR / "missing_feature_summary.csv"
)

# Save row-level feature availability
availability = df[
    [
        "row_id",
        "category_original",
        "answer_original",
        "prod.freq",
        "rarity_group",
        "all_lexical_features_available"
    ] + feature_columns
].copy()

availability.to_csv(
    OUTPUT_DIR / "feature_availability_report.csv",
    index=False
)

print("\n4. REPORTS SAVED")
print("missing_feature_summary.csv")
print("feature_availability_report.csv")

print("\nAnalysis completed.")

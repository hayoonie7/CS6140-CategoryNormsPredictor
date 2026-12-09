
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"

# Load existing reports
mapping = pd.read_csv(
    PROCESSED / "category_matching_review.csv"
)

overlap = pd.read_csv(
    PROCESSED / "answer_overlap_report.csv"
)

# Use the Banks & Connell category from the mapping
# for normalized and approved manual matches.
def get_banks_category(row):
    if row["review_status"] == "normalized_match":
        if "banks_connell_category" in row.index:
            return row["banks_connell_category"]

    if row["review_status"] == "approved":
        return row["candidate_manual_match"]

    if row["review_status"] == "needs_review":
        return row["candidate_manual_match"]

    return None


mapping["final_banks_category"] = mapping.apply(
    get_banks_category,
    axis=1
)

# Add overlap information using Castro category
overlap_columns = [
    "castro_category",
    "castro_answer_count",
    "banks_answer_count",
    "overlap_count",
    "overlap_answers"
]

available_columns = [
    col for col in overlap_columns if col in overlap.columns
]

final = mapping.merge(
    overlap[available_columns],
    on="castro_category",
    how="left"
)

# Calculate overlap percentage
final["overlap_pct_of_castro"] = (
    final["overlap_count"] /
    final["castro_answer_count"] * 100
).round(2)

# Add explanatory notes
notes = {
    "A building for religious services":
        "Semantic match with religious building; answer overlap not yet calculated.",

    "A natural earth formation":
        "Mapped to natural landform; retain original category wording.",

    "A type of vehicle":
        "Vehicle is broader than type of car; retain scope distinction.",

    "A unit of distance":
        "Unit of length is related but may include measurements beyond distance.",

    "A weather phenomenon":
        "Weather is broader than weather phenomenon; pending review.",

    "An article of furniture":
        "Mapped to furniture; retain original category wording."
}

final["mapping_notes"] = final["castro_category"].map(notes).fillna("")

# Add note for unmatched categories
final.loc[
    final["review_status"] == "unmatched",
    "mapping_notes"
] = "No approved Banks & Connell category match."

# Rename status for clarity
final = final.rename(
    columns={"review_status": "mapping_status"}
)

# Organize final columns
columns = [
    "castro_category",
    "final_banks_category",
    "mapping_status",
    "castro_answer_count",
    "banks_answer_count",
    "overlap_count",
    "overlap_pct_of_castro",
    "overlap_answers",
    "mapping_notes"
]

final = final[
    [col for col in columns if col in final.columns]
]

# Save final report
output_path = PROCESSED / "final_category_mapping.csv"
final.to_csv(output_path, index=False)

# Print summary
print("\nFINAL CATEGORY MAPPING REPORT")
print("Total Castro categories:", len(final))

print("\nMapping status:")
print(final["mapping_status"].value_counts().to_string())

print("\nCategories with overlap information:",
      final["overlap_count"].notna().sum())

print("\nCategories without overlap information:",
      final["overlap_count"].isna().sum())

print("\nSaved:", output_path)

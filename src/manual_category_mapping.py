
from pathlib import Path
import pandas as pd
import re

ROOT = Path(__file__).resolve().parents[1]

# Load the original category matching report
report_path = ROOT / "data" / "processed" / "category_matching_report.csv"
df = pd.read_csv(report_path)


# Normalize category names for comparison
def normalize(text):
    text = str(text).lower().strip()
    text = text.replace("’", "'")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"^(a|an|the)\s+", "", text)
    return " ".join(text.split())


# Manual category mappings and their review decisions
manual_matches = {
    "A four footed animal": ("four-legged animal", "approved"),
    "A gardener’s tool": ("gardening tool", "approved"),
    "A natural earth formation": ("natural landform", "needs_review"),
    "A precious stone": ("gemstone", "approved"),
    "A type of fabric": ("fabric", "approved"),
    "A type of fuel": ("fuel", "approved"),
    "A type of human dwelling": ("human dwelling", "approved"),
    "A type of reading material": ("reading material", "approved"),
    "A type of vehicle": ("vehicle", "needs_review"),
    "A unit of distance": ("unit of length", "needs_review"),
    "A weather phenomenon": ("weather", "needs_review"),
    "An alcoholic beverage": ("alcoholic drink", "approved"),
    "An article of clothing": ("clothing", "approved"),
    "An article of furniture": ("furniture", "needs_review"),
    "An occupation or profession": ("profession", "approved"),
    "A natural earth formation": ("natural landform", "approved"),
    "A type of vehicle": ("vehicle", "approved"),
    "A unit of distance": ("unit of length", "approved"),
    "A weather phenomenon": ("weather", "needs_review"),
    "An article of furniture": ("furniture", "approved"),
    "A building for religious services": ("religious building","approved"),

}


# Create lookup dictionaries
normalized_mapping = {
    normalize(category): details[0]
    for category, details in manual_matches.items()
}

manual_status = {
    normalize(category): details[1]
    for category, details in manual_matches.items()
}


# Add candidate manual matches
df["candidate_manual_match"] = df["castro_category"].apply(
    lambda category: normalized_mapping.get(normalize(category))
)


# Assign review statuses
df["review_status"] = "unmatched"

# Exact/normalized category matches
df.loc[
    df["match_status"] == "matched",
    "review_status"
] = "normalized_match"

# Manual category decisions
manual_mask = df["candidate_manual_match"].notna()

df.loc[manual_mask, "review_status"] = df.loc[
    manual_mask, "castro_category"
].apply(
    lambda category: manual_status[normalize(category)]
)


# Save the updated mapping report
output_path = (
    ROOT / "data" / "processed" / "category_matching_review.csv"
)

df.to_csv(output_path, index=False)


# Display results
print("\nCATEGORY MATCHING REVIEW")
print(df["review_status"].value_counts())

print("\nMANUAL CATEGORY MAPPINGS")
print(
    df[df["candidate_manual_match"].notna()][
        [
            "castro_category",
            "candidate_manual_match",
            "review_status"
        ]
    ].to_string(index=False)
)

print("\nUNMATCHED CATEGORIES")
print(
    df[df["review_status"] == "unmatched"][
        ["castro_category"]
    ].to_string(index=False)
)

print("\nUpdated file saved:", output_path)

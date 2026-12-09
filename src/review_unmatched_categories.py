
from pathlib import Path
import pandas as pd
import re

ROOT = Path(__file__).resolve().parents[1]

# Load category datasets
review_path = (
    ROOT / "data" / "processed" / "category_matching_review.csv"
)

banks_path = (
    ROOT / "data" / "raw" / "banks_connell"
    / "Referential version_Category level data.csv"
)

review = pd.read_csv(review_path)
banks = pd.read_csv(banks_path)


# Normalize category names
def normalize(text):
    text = str(text).lower().strip()
    text = text.replace("’", "'")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"^(a|an|the)\s+", "", text)
    return " ".join(text.split())


# Manually identified possible semantic equivalents.
# These are candidates only and require human review.
possible_matches = {
    "A building for religious services": [
        "religious building"
    ],
    "A part of speech": [
        "type of word"
    ],
    "A type of car": [
        "four-wheeled vehicle",
        "vehicle"
    ],
    "A type of footwear": [
        "clothing"
    ],
    "A thing that is green": [
        "green vegetable"
    ],
    "A member of the clergy": [
        "religion"
    ],
    "A liquid": [
        "body of water"
    ],
    "A thing that flies": [
        "bird",
        "bird of prey"
    ],
    "A thing made of wood": [
        "building material",
        "tool"
    ],
    "A type of music": [
        "art form"
    ],
    "A type of ship or boat": [
        "boat"
    ],
}


# Keep only unmatched Castro categories
unmatched = review[
    review["review_status"] == "unmatched"
].copy()

banks_lookup = {
    normalize(category): category
    for category in banks["category"].dropna().unique()
}

results = []

for _, row in unmatched.iterrows():
    castro_category = row["castro_category"]

    candidates = possible_matches.get(castro_category, [])

    if not candidates:
        results.append({
            "castro_category": castro_category,
            "banks_candidate": "",
            "review_status": "no_candidate_identified"
        })
        continue

    for candidate in candidates:
        matched_bank_category = banks_lookup.get(
            normalize(candidate)
        )

        if matched_bank_category:
            results.append({
                "castro_category": castro_category,
                "banks_candidate": matched_bank_category,
                "review_status": "needs_manual_review"
            })
        else:
            results.append({
                "castro_category": castro_category,
                "banks_candidate": candidate,
                "review_status": "candidate_not_found"
            })


# Save candidate report
output_path = (
    ROOT / "data" / "processed"
    / "unmatched_category_candidates.csv"
)

results_df = pd.DataFrame(results)
results_df.to_csv(output_path, index=False)


# Display results
print("\nUNMATCHED CATEGORY REVIEW")
print("Original unmatched categories:", len(unmatched))

print("\nPOSSIBLE MATCHES")
print(
    results_df[
        results_df["review_status"] == "needs_manual_review"
    ].to_string(index=False)
)

print("\nCATEGORIES WITHOUT IDENTIFIED CANDIDATES")
print(
    results_df[
        results_df["review_status"] == "no_candidate_identified"
    ][["castro_category"]].to_string(index=False)
)

print("\nSaved:", output_path)

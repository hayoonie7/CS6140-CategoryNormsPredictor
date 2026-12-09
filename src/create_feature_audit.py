from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "data" / "processed" / "feature_audit.csv"

feature_groups = {
    "target": [
        "prod.freq"
    ],
    "candidate_predictor": [
        "category_clean",
        "domain",
        "answer_char_count",
        "answer_token_count",
        "wordfreq.SUBTLEXUK",
        "AoA.Kuperman",
        "concreteness.Brysbaert",
        "word.length",
        "FREQcount",
        "CDcount",
        "SUBTLWF",
        "Lg10WF",
        "SUBTLCD",
        "Lg10CD"
    ],
    "exclude_target_leakage": [
        "prod.freq.percent",
        "mean.rank",
        "first.rank.freq",
        "first.rank.freq.percent",
        "weighted.rank",
        "mean.RT",
        "typicality"
    ],
    "exclude_identifier_or_duplicate_text": [
        "row_id",
        "category",
        "category_original",
        "answer_original",
        "answer_clean",
        "match_key",
        "Word",
        "SUBTLEX_US_match_status"
    ]
}

rows = []

for group, columns in feature_groups.items():
    for column in columns:
        rows.append({
            "column": column,
            "role": group
        })

audit = pd.DataFrame(rows)
audit.to_csv(OUTPUT_PATH, index=False)

print("FEATURE AUDIT")
print(audit.to_string(index=False))
print("\nSaved:", OUTPUT_PATH)
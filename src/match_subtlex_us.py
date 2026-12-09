
from pathlib import Path
import pandas as pd
import re

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"

ITEM_PATH = PROCESSED / "banks_connell_cleaned.csv"

SUBTLEX_PATH = (
    RAW / "subtlex_us"
    / "SUBTLEXus74286wordstextversion.txt"
)

OUTPUT_PATH = PROCESSED / "banks_connell_subtlex_us.csv"


def normalize_text(value):
    if pd.isna(value):
        return ""

    value = str(value).lower().strip()
    value = value.replace("’", "'")
    value = re.sub(r"\s+", " ", value)

    return value


# Load cleaned Banks & Connell data
items = pd.read_csv(ITEM_PATH)

# Load SUBTLEX-US data
subtlex = pd.read_csv(
    SUBTLEX_PATH,
    sep="\t"
)

# Normalize words in both datasets
items["match_key"] = items["answer_clean"].apply(
    normalize_text
)

subtlex["match_key"] = subtlex["Word"].apply(
    normalize_text
)

# Check duplicate vocabulary keys
duplicate_keys = subtlex["match_key"].duplicated().sum()

print("\nSUBTLEX-US DUPLICATE KEYS:", duplicate_keys)

# Keep the relevant SUBTLEX-US columns
subtlex_columns = [
    "match_key",
    "Word",
    "FREQcount",
    "CDcount",
    "SUBTLWF",
    "Lg10WF",
    "SUBTLCD",
    "Lg10CD"
]

subtlex_selected = subtlex[subtlex_columns].copy()

# Merge without replacing original SUBTLEX-UK values
result = items.merge(
    subtlex_selected,
    on="match_key",
    how="left",
    validate="many_to_one"
)

# Identify match status
result["SUBTLEX_US_match_status"] = (
    result["Word"].notna()
    .map({
        True: "matched",
        False: "not_matched"
    })
)

# Calculate coverage
matched = result["Word"].notna().sum()
total = len(result)

print("\nSUBTLEX-US MATCHING REPORT")
print("Total answer rows:", total)
print("Matched rows:", matched)
print("Unmatched rows:", total - matched)
print("Match percentage:", round(matched / total * 100, 2))

print("\nMATCH STATUS")
print(result["SUBTLEX_US_match_status"].value_counts())

# Check how many missing SUBTLEX-UK frequency values
# can potentially be supplemented by SUBTLEX-US
uk_missing = result["wordfreq.SUBTLEXUK"].isna()
us_available = result["SUBTLWF"].notna()

recoverable = (uk_missing & us_available).sum()

print("\nFREQUENCY COVERAGE")
print("Missing SUBTLEX-UK frequency:", uk_missing.sum())
print("Potentially supplementable with SUBTLEX-US:", recoverable)

# Save enriched dataset
result.to_csv(OUTPUT_PATH, index=False)

print("\nSaved enriched dataset:")
print(OUTPUT_PATH)

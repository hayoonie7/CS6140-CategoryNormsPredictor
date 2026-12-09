from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "data" / "processed" / "banks_connell_subtlex_us.csv"
OUTPUT_PATH = ROOT / "data" / "processed" / "banks_connell_with_text_features.csv"

df = pd.read_csv(INPUT_PATH)

# Calculate features from the cleaned answer text
df["answer_char_count"] = df["answer_clean"].fillna("").str.len()

df["answer_token_count"] = (
    df["answer_clean"]
    .fillna("")
    .str.split()
    .str.len()
)

print("\nTEXT FEATURE REPORT")
print("Total rows:", len(df))
print("Missing character counts:", df["answer_char_count"].isna().sum())
print("Missing token counts:", df["answer_token_count"].isna().sum())

print("\nFEATURE SUMMARY")
print(df[["answer_char_count", "answer_token_count"]].describe())

df.to_csv(OUTPUT_PATH, index=False)

print("\nSaved dataset:")
print(OUTPUT_PATH)
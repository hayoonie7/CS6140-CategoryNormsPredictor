
from pathlib import Path
import pandas as pd
import re
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"

banks_path = DATA / "banks_connell" / "Referential version_Category level data.csv"
castro_path = DATA / "castro" / "13428_2020_1454_MOESM1_ESM.docx"

banks = pd.read_csv(banks_path)
doc = Document(castro_path)

def normalize(text):
    text = text.lower().strip()
    text = re.sub(r"^\s*\d+\.\s*", "", text)
    text = re.sub(r"^(a|an|the)\s+", "", text)
    text = text.replace("colour", "color")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())

banks_categories = sorted(banks["category"].unique())

castro_categories = []
for p in doc.paragraphs:
    text = p.text.strip()
    if re.match(r"^\d+\.", text):
        castro_categories.append(
            re.sub(r"^\s*\d+\.\s*", "", text)
        )

bank_norm = {normalize(c): c for c in banks_categories}

matched = []
unmatched = []

for category in castro_categories:
    key = normalize(category)

    if key in bank_norm:
        matched.append((category, bank_norm[key]))
    else:
        unmatched.append(category)

print("\nEXACT / NORMALIZED MATCHES\n")
for castro, bank in matched:
    print(f"{castro}  -->  {bank}")

print("\nUNMATCHED CATEGORIES\n")
for category in unmatched:
    print(category)

print("\nSUMMARY")
print("Castro categories:", len(castro_categories))
print("Matched:", len(matched))
print("Unmatched:", len(unmatched))

output = ROOT / "data" / "processed"
output.mkdir(parents=True, exist_ok=True)

report = pd.DataFrame([
    {
        "castro_category": c,
        "banks_connell_category": bank_norm.get(normalize(c), ""),
        "match_status": "matched" if normalize(c) in bank_norm else "unmatched"
    }
    for c in castro_categories
])

report.to_csv(output / "category_matching_report.csv", index=False)

print("\nReport saved successfully.")

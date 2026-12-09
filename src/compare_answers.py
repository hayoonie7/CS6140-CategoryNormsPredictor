
from pathlib import Path
import pandas as pd
import re
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"

# Load Banks & Connell item data
items = pd.read_csv(
    DATA / "banks_connell" / "Referential version_Item level data.csv"
)

# Load category mapping report
mapping = pd.read_csv(
    ROOT / "data" / "processed" / "category_matching_review.csv"
)

# Load Castro document
doc = Document(DATA / "castro" / "13428_2020_1454_MOESM1_ESM.docx")

def normalize(text):
    text = str(text).lower().strip()
    text = text.replace("’", "'")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())

# Extract answers from Castro tables
results = []

for i, row in mapping.iterrows():
    category = row["castro_category"]
    table_index = i

    if table_index >= len(doc.tables):
        continue

    table = doc.tables[table_index]
    castro_answers = set()

    for table_row in table.rows[2:]:
        answer = table_row.cells[0].text.strip()
        if answer:
            castro_answers.add(normalize(answer))

    bank_category = row["banks_connell_category"]

    if pd.isna(bank_category) or not bank_category:
        bank_category = row["candidate_manual_match"]

    if pd.isna(bank_category) or not bank_category:
        continue

    bank_answers = set(
        items.loc[
            items["category"].map(normalize) == normalize(bank_category),
            "category.member"
        ].map(normalize)
    )

    overlap = castro_answers.intersection(bank_answers)

    results.append({
        "castro_category": category,
        "banks_category": bank_category,
        "castro_answer_count": len(castro_answers),
        "banks_answer_count": len(bank_answers),
        "overlap_count": len(overlap),
        "overlap_answers": "; ".join(sorted(overlap))
    })

output = ROOT / "data" / "processed" / "answer_overlap_report.csv"
pd.DataFrame(results).to_csv(output, index=False)

print("Answer overlap report saved:", output)
print(pd.DataFrame(results).to_string(index=False))

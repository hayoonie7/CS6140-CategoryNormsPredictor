
from pathlib import Path
import pandas as pd
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"

# Load item-level dataset
path = DATA / "banks_connell" / "Referential version_Item level data.csv"
df = pd.read_csv(path)

print("\n--- FIRST 10 ANSWER RECORDS ---")
print(df.head(10).to_string(index=False))

print("\n--- CATEGORY SUMMARY ---")
print("Unique categories:", df["category"].nunique())
print(df["domain"].value_counts(dropna=False))

print("\n--- PRODUCTION FREQUENCY ---")
print(df["prod.freq"].describe())

print("\n--- PRODUCTION FREQUENCY PERCENTAGE ---")
print(df["prod.freq.percent"].describe())

print("\n--- MOST FREQUENT ANSWERS ---")
print(df.nlargest(10, "prod.freq")[
    ["category", "category.member", "prod.freq", "prod.freq.percent"]
].to_string(index=False))

print("\n--- LEAST FREQUENT ANSWERS ---")
print(df.nsmallest(10, "prod.freq")[
    ["category", "category.member", "prod.freq", "prod.freq.percent"]
].to_string(index=False))

# Inspect Castro document
doc_path = DATA / "castro" / "13428_2020_1454_MOESM1_ESM.docx"
doc = Document(doc_path)

print("\n--- CASTRO DOCUMENT: FIRST 15 NONEMPTY PARAGRAPHS ---")
paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
for p in paragraphs[:15]:
    print(p)

print("\n--- CASTRO DOCUMENT: TABLE 1 ---")
for row in doc.tables[0].rows[:8]:
    print([cell.text.strip() for cell in row.cells])

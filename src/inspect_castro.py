
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "data" / "raw" / "castro" / "13428_2020_1454_MOESM1_ESM.docx"

doc = Document(path)

print("CASTRO CATEGORY LIST\n")

for p in doc.paragraphs:
    text = p.text.strip()
    if text and (
        text[:1].isdigit()
        and len(text) > 2
        and text.split(".", 1)[0].isdigit()
    ):
        print(text)

print("\nTOTAL TABLES:", len(doc.tables))

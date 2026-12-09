
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

path = (
    ROOT / "data" / "raw" / "banks_connell"
    / "Referential version_Category level data.csv"
)

df = pd.read_csv(path)

print("BANKS & CONNELL: ALL 117 CATEGORIES\n")

for i, category in enumerate(sorted(df["category"].unique()), 1):
    print(f"{i}. {category}")

print("\nTOTAL CATEGORIES:", df["category"].nunique())

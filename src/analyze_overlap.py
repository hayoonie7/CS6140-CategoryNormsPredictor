from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

report = pd.read_csv(
    ROOT / "data" / "processed" / "overlap_analysis.csv"
)

print("\nOVERLAP BY MATCHING STATUS")

summary = report.groupby("review_status").agg(
    category_count=("castro_category", "count"),
    average_overlap=("overlap_pct_of_castro", "mean"),
    total_shared_answers=("overlap_count", "sum"),
    total_castro_answers=("castro_answer_count", "sum")
).round(2)

print(summary.to_string())

print("\nCONFIRMED NORMALIZED MATCHES")
confirmed = report[
    report["review_status"] == "normalized_match"
]

print(
    confirmed[
        [
            "castro_category",
            "overlap_count",
            "castro_answer_count",
            "overlap_pct_of_castro"
        ]
    ].to_string(index=False)
)

print("\nMANUAL CANDIDATES NEEDING REVIEW")
manual = report[
    report["review_status"] == "manual_review_required"
]

print(
    manual[
        [
            "castro_category",
            "banks_category",
            "overlap_count",
            "overlap_pct_of_castro"
        ]
    ].to_string(index=False)
)
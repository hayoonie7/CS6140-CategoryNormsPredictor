"""Split-half noise ceiling for within-category production frequency.

Each category was seen by 20 participants, so production counts are noisy.
We randomly split each category's participants into two halves of 10,
count how many in each half produced every answer, and correlate the halves
(Spearman, per category). The Spearman-Brown correction estimates the
reliability of the full 20-person counts. A model's per-category Spearman
should be judged against this value, not against 1.0.

Run from the repository root:
    python src/noise_ceiling.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
TRIALS = ROOT / "data/raw/banks_connell/Trial level data.csv"
OUT = ROOT / "results"
N_SPLITS = 200


def main(include_single_mentions=True):
    t = pd.read_csv(TRIALS)
    t["member"] = t["category.member"].astype(str).str.lower().str.strip()
    t = t.drop_duplicates(["category", "participant", "member"])
    rng = np.random.default_rng(0)
    rows = []
    for cat, g in t.groupby("category"):
        people = g["participant"].unique()
        counts = g.groupby("member")["participant"].apply(set)
        if not include_single_mentions:
            counts = counts[counts.map(len) >= 2]
        rhos = []
        for _ in range(N_SPLITS):
            half = set(rng.choice(people, size=len(people) // 2, replace=False))
            a = counts.map(lambda s: len(s & half))
            b = counts.map(lambda s: len(s - half))
            if a.nunique() > 1 and b.nunique() > 1:
                rhos.append(spearmanr(a, b)[0])
        r = np.nanmean(rhos)
        rows.append({"category": cat, "n_participants": len(people), "n_answers": len(counts),
                     "split_half_spearman": r, "spearman_brown": 2 * r / (1 + r)})
    res = pd.DataFrame(rows).sort_values("spearman_brown")
    tag = "all_answers" if include_single_mentions else "answers_2plus"
    res.to_csv(OUT / f"noise_ceiling_{tag}.csv", index=False)
    r_mean = res.split_half_spearman.mean()
    # Spearman-Brown is applied to the mean split-half r: averaging per-category
    # corrected values is distorted by categories with negative r.
    print(f"[{tag}] mean split-half r {r_mean:.3f} -> Spearman-Brown {2 * r_mean / (1 + r_mean):.3f}; "
          f"median split-half r {res.split_half_spearman.median():.3f}")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    main(True)
    main(False)

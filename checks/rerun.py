import sys, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from scipy.stats import spearmanr
root = sys.argv[1]; mine = sys.argv[2]
sys.path.insert(0, mine)
from features import build_features
df = pd.read_csv(f"{root}/data/processed/banks_connell_with_semantic_features.csv")
y = np.log(df["prod.freq"]); g = df["category_clean"]
cats = np.array(sorted(g.unique()))
splits = []
for r in range(5):
    for tr, te in KFold(5, shuffle=True, random_state=42 + r).split(cats):
        splits.append((r, np.flatnonzero(g.isin(cats[tr])), np.flatnonzero(g.isin(cats[te]))))
mine_X = build_features(df, f"{root}/data/raw/subtlex_us/SUBTLEXus74286wordstextversion.txt")
for c in mine_X: df["mine_" + c] = mine_X[c].values
def run(model, cols, indicator=True):
    maes, rhos = [], []
    for r, tr, te in splits:
        p = Pipeline([("imp", SimpleImputer(strategy="median", add_indicator=indicator)),
                      ("sc", StandardScaler()), ("m", model)])
        p.fit(df.iloc[tr][cols], y.iloc[tr]); pr = np.clip(p.predict(df.iloc[te][cols]), 0, np.log(20))
        maes.append(mean_absolute_error(y.iloc[te], pr))
        fr = pd.DataFrame({"c": g.iloc[te].values, "a": y.iloc[te].values, "p": pr})
        rhos += [spearmanr(s.a, s.p)[0] for _, s in fr.groupby("c") if s.a.nunique() > 1 and s.p.nunique() > 1]
    return round(np.mean(maes), 3), round(np.nanmean(rhos), 3)
rf = lambda: RandomForestRegressor(100, random_state=42, n_jobs=-1)
leaky = ["wordfreq.SUBTLEXUK", "AoA.Kuperman", "concreteness.Brysbaert"]
team = ["answer_char_count","answer_token_count","wordfreq.SUBTLEXUK","AoA.Kuperman","concreteness.Brysbaert","Lg10WF","Lg10CD","semantic_similarity"]
clean = [c for c in team if c not in leaky]
df["is_missing_SUBTLEXUK_only"] = df["wordfreq.SUBTLEXUK"].isna().astype(int)
mine_cols = [c for c in df if c.startswith("mine_")]
rows = [
 ("Random Forest, all 8 features (as reported)", run(rf(), team)),
 ("word-frequency baseline (SUBTLEX-UK + missing flag)", run(Ridge(1.0), ["wordfreq.SUBTLEXUK"])),
 ("Only the 'SUBTLEX-UK is missing' flag, nothing else", run(Ridge(1.0), ["is_missing_SUBTLEXUK_only"], False)),
 ("Leak-free features, Random Forest", run(rf(), clean)),
 ("Leak-free features, Ridge", run(Ridge(1.0), clean)),
 ("Leak-free features + semantic similarity, Ridge", run(Ridge(1.0), mine_cols + ["semantic_similarity"], False)),
 ("Leak-free features + semantic similarity, Random Forest", run(rf(), mine_cols + ["semantic_similarity"], False)),
 ("Semantic similarity only, Ridge", run(Ridge(1.0), ["semantic_similarity"], False)),
]
out = pd.DataFrame([(n, m, s) for n, (m, s) in rows], columns=["setup", "log_MAE", "spearman_in_category"])
print(out.to_string(index=False)); out.to_csv(sys.argv[3], index=False)

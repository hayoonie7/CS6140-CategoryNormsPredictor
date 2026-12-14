"""Leak-free feature construction for the Banks & Connell answer-rarity task.

Why this exists
---------------
The lexical columns that ship with the Banks & Connell item file
(wordfreq.SUBTLEXUK, word.length, AoA.Kuperman, concreteness.Brysbaert) were
only computed by the original authors for answers produced by 2+ participants.
They are missing for ~99.8% of answers with prod.freq == 1 and present for
~86-100% of the rest, so "is this column missing?" almost perfectly predicts
the target. Any model that sees those columns (or their missingness, e.g. a
tree model with native NaN handling) learns the data-collection artifact, not
anything about words.

Every feature below is instead computed the same way for every answer, from
resources that exist before any human data is collected (SUBTLEX-US and the
answer string itself), so it would be available for a brand-new prompt.
"""
import re
import numpy as np
import pandas as pd

# SUBTLEX-US corpus size, in millions of tokens and types (van Heuven et al., 2014)
CORPUS_MILLIONS = 51.0
TYPES_MILLIONS = 0.074286
ZIPF_ABSENT = np.log10(1 / (CORPUS_MILLIONS + TYPES_MILLIONS)) + 3  # ~1.29


def zipf_from_count(count):
    count = np.asarray(count, dtype=float)
    return np.log10((count + 1) / (CORPUS_MILLIONS + TYPES_MILLIONS)) + 3


def load_subtlex(path):
    sub = pd.read_csv(path, sep="\t")
    sub["key"] = sub["Word"].astype(str).str.lower().str.strip()
    sub = sub.drop_duplicates("key")
    return dict(zip(sub["key"], sub["FREQcount"])), dict(zip(sub["key"], sub["CDcount"]))


def tokens(text):
    return [t for t in re.split(r"[\s\-/]+", str(text).lower()) if t]


def merge_duplicate_answers(df):
    """Rows that collapse to the same (category, answer) after cleaning are the
    same answer split by a stray character (e.g. a trailing space), so their
    production counts are summed."""
    key = ["category_clean", "answer_clean"]
    dup = df.duplicated(key, keep=False)
    if not dup.any():
        return df
    first = df[dup].groupby(key, as_index=False).first()
    first["prod.freq"] = df[dup].groupby(key)["prod.freq"].sum().values
    return pd.concat([df[~dup], first], ignore_index=True)


def build_features(df, subtlex_path):
    freq, cd = load_subtlex(subtlex_path)
    out = pd.DataFrame(index=df.index)

    whole = df["answer_clean"].str.lower().str.strip()
    out["in_subtlex"] = whole.map(lambda w: w in freq).astype(int)

    def token_stats(text):
        toks = tokens(text)
        z = [zipf_from_count(freq.get(t, 0)) for t in toks] or [ZIPF_ABSENT]
        c = [np.log10(cd.get(t, 0) + 1) for t in toks] or [0.0]
        return np.mean(z), np.min(z), np.mean(c), np.mean([t in freq for t in toks]) if toks else 0.0

    stats = whole.map(token_stats)
    tok_mean = stats.map(lambda s: s[0])
    tok_min = stats.map(lambda s: s[1])

    # Whole-string frequency if the exact answer is in SUBTLEX-US; otherwise the
    # mean of its tokens' frequencies (multi-word answers); otherwise "absent".
    whole_zipf = whole.map(lambda w: zipf_from_count(freq[w]) if w in freq else np.nan)
    out["zipf_us"] = whole_zipf.fillna(tok_mean)
    out["zipf_us_min_token"] = tok_min
    out["log_cd_us"] = whole.map(lambda w: np.log10(cd[w] + 1) if w in cd else np.nan).fillna(stats.map(lambda s: s[2]))
    out["token_coverage"] = stats.map(lambda s: s[3])

    out["char_count"] = df["answer_char_count"]
    out["token_count"] = df["answer_token_count"]
    out["is_multiword"] = (df["answer_token_count"] > 1).astype(int)
    out["is_concrete"] = (df["domain"].fillna("Abstract") == "Concrete").astype(int)

    # The target is commonness *within* a category, so frequency relative to
    # the other answers in the same category is often more informative than
    # its absolute value. These use only answer-side information.
    g = df["category_clean"]
    for col in ["zipf_us", "log_cd_us"]:
        out[f"{col}_z_in_cat"] = out.groupby(g)[col].transform(
            lambda s: (s - s.mean()) / (s.std(ddof=0) or 1.0))
        out[f"{col}_pct_in_cat"] = out.groupby(g)[col].rank(pct=True)
    return out


SOURCE_LEXICAL_COLUMNS = ["wordfreq.SUBTLEXUK", "word.length", "AoA.Kuperman", "concreteness.Brysbaert"]

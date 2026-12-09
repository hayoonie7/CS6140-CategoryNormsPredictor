

\# Data Dictionary and Modeling Handoff



\## Main file



`data/processed/banks\_connell\_with\_text\_features.csv`



This file contains the Banks \& Connell item-level records after text cleaning, SUBTLEX-US matching, and text-feature engineering.



\## Core columns



| Column | Description |

|---|---|

| `row\_id` | Identifier assigned during preprocessing |

| `category` | Original category label |

| `category.member` | Original answer text |

| `domain` | Source domain field; one value is missing |

| `prod.freq` | Number of participants producing the answer; current target candidate |

| `prod.freq.percent` | Percentage associated with production frequency |

| `mean.rank` | Mean response rank |

| `first.rank.freq` | First-rank frequency |

| `first.rank.freq.percent` | First-rank frequency percentage |

| `weighted.rank` | Weighted response rank |

| `mean.RT` | Mean response time |

| `typicality` | Original typicality measure |

| `wordfreq.SUBTLEXUK` | Original SUBTLEX-UK word-frequency feature |

| `word.length` | Original source word-length feature; definition needs confirmation |

| `AoA.Kuperman` | Age-of-acquisition feature from the original source |

| `concreteness.Brysbaert` | Concreteness feature from the original source |



\## Cleaning and text columns



| Column | Description |

|---|---|

| `category\_original` | Original category text preserved before normalization |

| `answer\_original` | Original answer text preserved before normalization |

| `category\_clean` | Lowercase, trimmed, whitespace-normalized category |

| `answer\_clean` | Lowercase, trimmed, whitespace-normalized answer |

| `match\_key` | Normalized answer key used for SUBTLEX-US matching |



\## SUBTLEX-US columns



| Column | Description |

|---|---|

| `Word` | Matched SUBTLEX-US word entry |

| `FREQcount` | SUBTLEX-US frequency count |

| `CDcount` | SUBTLEX-US contextual diversity count |

| `SUBTLWF` | SUBTLEX-US frequency per million words |

| `Lg10WF` | Log-transformed SUBTLEX-US frequency measure |

| `SUBTLCD` | SUBTLEX-US contextual diversity measure |

| `Lg10CD` | Log-transformed contextual diversity measure |

| `SUBTLEX\_US\_match\_status` | Whether the normalized answer matched a SUBTLEX-US entry |



SUBTLEX-US values are supplementary features. They must not replace SUBTLEX-UK values because the resources differ.



\## Engineered text features



| Column | Description |

|---|---|

| `answer\_char\_count` | Number of characters in `answer\_clean` |

| `answer\_token\_count` | Number of whitespace-separated tokens in `answer\_clean` |



These are newly calculated features. They do not overwrite the original `word.length` field.



\## Preliminary modeling roles



\### Target candidate



\- `prod.freq`



\### Candidate predictors



\- `category\_clean`

\- `domain`

\- `answer\_char\_count`

\- `answer\_token\_count`

\- `wordfreq.SUBTLEXUK`

\- `AoA.Kuperman`

\- `concreteness.Brysbaert`

\- `word.length` (pending definition check)

\- `FREQcount`

\- `CDcount`

\- `SUBTLWF`

\- `Lg10WF`

\- `SUBTLCD`

\- `Lg10CD`



These are candidates only. The modeling team must decide which are appropriate and available at prediction time.



\### Potential leakage columns



Do not use these as predictors without careful justification:



\- `prod.freq.percent`

\- `mean.rank`

\- `first.rank.freq`

\- `first.rank.freq.percent`

\- `weighted.rank`

\- `mean.RT`

\- `typicality`



They are derived from human response behavior and may reveal information about the target.



\### Identifier or matching columns



\- `row\_id`

\- `category`

\- `category\_original`

\- `answer\_original`

\- `answer\_clean`

\- `match\_key`

\- `Word`

\- `SUBTLEX\_US\_match\_status`



These are not automatically model predictors. Text may be transformed into appropriate features separately.



\## Missing-value notes



The enriched dataset retains missing values.



Important missingness counts:



| Feature | Missing rows |

|---|---:|

| `typicality` | 3,519 |

| `wordfreq.SUBTLEXUK` | 3,375 |

| `word.length` | 3,024 |

| `AoA.Kuperman` | 3,712 |

| `concreteness.Brysbaert` | 3,580 |

| SUBTLEX-US matched fields | 1,652 |



Do not replace missing values with zero automatically. Missingness is associated with answer production frequency, so dropping incomplete rows may introduce selection bias.



\## Category mapping notes



`final\_category\_mapping.csv` contains 70 Castro category labels:



\- 24 normalized matches

\- 15 approved manual mappings

\- 1 mapping requiring review

\- 30 unmatched categories



The pending weather mapping is not approved because the Banks \& Connell category is broader. Unmatched categories should not be treated as equivalent without review.



Castro's tables report selected exemplars, not a complete list of every response. Overlap percentages are descriptive and do not establish that the datasets are interchangeable.



\## Data quality notes



\- 5,475 rows were retained during cleaning.

\- Two repeated category-answer records were flagged and preserved.

\- The repeated records have different response statistics and should not be deleted without source-level investigation.

\- One `domain` value is missing.

\- No SUBTLEX-US duplicate normalized matching keys were found.



\## Modeling handoff checklist



1\. Confirm the target definition and whether the task is regression, ranking, or classification.

2\. Confirm the definition of `word.length`.

3\. Finalize predictor columns and leakage exclusions.

4\. Decide on missing-value treatment and missingness indicators.

5\. Review category mapping decisions.

6\. Choose an evaluation strategy that tests generalization to unseen categories if required.

7\. Keep all preprocessing reproducible and fit learned transformations on training data only.




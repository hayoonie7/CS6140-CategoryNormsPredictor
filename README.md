### \# CS6140 – Category Norms Predictor

###### \## Project overview

###### 

###### This project explores whether the rarity of human-generated answers in category-naming tasks can be predicted using linguistic and lexical features.

###### 

###### The current data preparation work focuses on the Banks \& Connell category-norm dataset, with supplementary comparison against Castro et al. and lexical information from SUBTLEX-US.

###### 

###### \## Current dataset

###### 

###### Main enriched dataset:

###### 

###### `data/processed/banks\_connell\_with\_text\_features.csv`

###### 

###### \- 5,475 answer-level records

###### \- 117 categories

###### \- 4,433 unique normalized answers

###### \- Original observations preserved

###### \- Cleaned text fields and additional lexical features

###### \- SUBTLEX-US matching information

###### 

###### This is an enriched working dataset. Final predictor selection, missing-value treatment, target transformation, and evaluation design remain modeling decisions.

###### 

###### \## Repository structure

###### 

###### ```text

###### data/

###### &#x20; raw/

###### &#x20;   banks\_connell/

###### &#x20;   castro/

###### &#x20;   subtlex\_us/

###### &#x20; processed/

###### src/

###### README.md

###### docs/

###### &#x20; data\_dictionary.md

###### ```

###### 

###### \## Data preparation completed

###### 

###### 1\. Inspected the source datasets and their structure.

###### 2\. Cleaned category and answer text while preserving original text.

###### 3\. Reviewed repeated category-answer records without deleting them.

###### 4\. Compared category labels between Banks \& Connell and Castro.

###### 5\. Analyzed answer overlap between the two norm datasets.

###### 6\. Analyzed missing lexical feature values.

###### 7\. Matched answer strings against SUBTLEX-US.

###### 8\. Created answer character-count and token-count features.

###### 9\. Prepared a preliminary feature audit.

###### 

###### \## Important findings

###### 

###### \- Exact normalized matching found 3,823 of 5,475 answer rows in SUBTLEX-US (69.83%).

###### \- SUBTLEX-US frequency values are retained separately from SUBTLEX-UK values.

###### \- 3,375 rows lack the original SUBTLEX-UK frequency value.

###### \- 1,798 of those rows have a SUBTLEX-US frequency value available.

###### \- Lexical feature missingness is associated with answer production frequency.

###### \- Two repeated category-answer records were retained because their source statistics differ.

###### \- Castro's published tables include only selected exemplars. Missing answers in those tables should not be interpreted as answers never produced.

###### 

###### \## Target and leakage considerations

###### 

###### `prod.freq` is the current target candidate.

###### 

###### Columns derived from human response behavior, including `prod.freq.percent`, `mean.rank`, `first.rank.freq`, `first.rank.freq.percent`, `weighted.rank`, `mean.RT`, and `typicality`, should not be used as predictors without a clear justification. They may leak information about the target.

###### 

###### The feature audit in `data/processed/feature\_audit.csv` is provisional. The modeling team should finalize predictors and preprocessing decisions.

###### 

###### \## Pending decisions for modeling

###### 

###### \- Confirm the intended target definition and whether a transformation or rarity threshold is required.

###### \- Confirm the meaning of the original `word.length` variable.

###### \- Decide how missing lexical features will be handled.

###### \- Review category mappings marked `needs\_review` and `unmatched`.

###### \- Decide how category information will be handled for unseen-category evaluation.

###### \- Perform validation, cross-validation, and model evaluation using an appropriate split strategy.

###### 

###### \## Reproducibility

###### 

###### Run scripts from the repository root.

###### 

###### Dependencies used by the current preparation scripts:

###### 

###### ```bash

###### pip install pandas python-docx

###### ```

###### 

###### Example:

###### 

###### ```bash

###### python src/clean\_item\_data.py

###### python src/match\_subtlex\_us.py

###### python src/create\_text\_features.py

###### ```

###### 

###### See `docs/data\_dictionary.md` for column descriptions and handoff notes.

###### 

###### \## Team handoff

###### 

###### Data exploration, cleaning, category comparison, missingness analysis, and preliminary feature engineering were prepared by Swetha.

###### 

###### The enriched dataset and documentation are intended for handoff to Siddarth for model implementation, validation, and evaluation. Research and literature review are handled separately by the team.

###### 


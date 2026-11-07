# Exclusions and source preference

`src/merge.py` merges datasets into a table for these reasons:
 - To fill potential gaps in data between datasets.
 - To keep the more reliable data when compared.

The merge does the join on `app_id` and index from both sources.
Tt does not exclude records.
Where both sources have a non-missing value for the same `app_id` and
field, the FronkonGames value takes precedence.
Its data is typed and is more reliable for this analysis than Hubert's
from my judgement. Hubert's values fill missing FronkonGames fields.

Differences between shared values are summarized by field in
`datasets/processed/conflict_counts.csv` because listing every overwritten value
individually is impractical.
`src/integration_test.py` is what checks the consistency of conflicts and
prints a summary into the console.

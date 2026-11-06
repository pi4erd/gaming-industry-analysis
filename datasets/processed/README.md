# Processed Datasets

Processed datasets are basically cache. They will not be uploaded, they must be
generated based on raw data.

## Notes

- `games.json` dataset has missingness of 0 on every column. It
seems to be caused by the dataset using zero-values (0 or "", or [])
as placeholder, instead of null or NaN - which load.py counts as invalid values.

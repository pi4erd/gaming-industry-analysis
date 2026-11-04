# Changelog

## Version 0.1.0

This project has moved from a minimal repository skeleton to a more structured data-analysis workflow centered on a clear research question and reproducible data acquisition.

### Added
- A project structure for a gaming industry analysis workflow, including the dataset folders, source metadata, and Python package layout.
- A dataset-loading pipeline in `src/load.py` that reads source definitions from `datasets/raw/sourcelist.txt` and downloads Kaggle datasets into the raw data area.
- A Kaggle-based acquisition flow using `kagglehub`, with explicit handling for already-downloaded files so repeated runs do not re-fetch data unnecessarily.
- Per-dataset JSON metadata sidecars recording source reference, SHA-256 hash, retrieval and profiling timestamps, dimensions, column names and types, missingness, duplicate rows and IDs, and release-date coverage.
- Raw dataset documentation describing the metadata sidecar structure and clarifying that Kaggle dataset versions are not currently captured.
- Documentation clarifying repository purpose, project structure, and the expected reproduction flow.
- AI_USAGE and CHANGELOG.md. CHANGELOG.md may not be updated so it is better to refer to commit history
and the changelog included in the signed tags.

### Updated
- The project charter was narrowed to a single, decision-oriented question focused on a specific segment of the Steam PC gaming market.
- The dataset documentation was simplified and clarified to emphasize provenance, terms, and the practical constraints of working with public gaming datasets.
- Metadata profiling now handles nested JSON values during duplicate checks, records a distinct `column_count` alongside the `columns` list, and transposes wide tables before profiling.
- Repository documentation was tightened to make the project easier to follow and more consistent with a student assignment workflow.

### Overall impact
- The repository now has a clearer analytical scope, a reproducible dataset-loading process, and a cleaner documentation trail.
- The emphasis is no longer on broad exploratory work, but on a focused, defensible analysis grounded in curated external data sources and documented project decisions.

Many changes were made to reflect the feedback received. Please review with care.

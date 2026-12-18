# Changelog

## 2026-12-18 (changes since commit 16c08d5)

### Added
- Raw-dataset validation against checked metadata and checksum baselines,
including a negative control for independently identified source data.
- An integration and merge workflow that reconciles the source datasets,
reports unmatched keys, duplicates, and selected-column conflicts, and saves
the integration summary for reproducibility checks.
- Extracted classification and visualization scripts for usable RPG data,
including MMO, single-player/co-op, single-player-only, and excluded groups,
along with aggregate and owner-distribution plots.
- Visualization of the final tables, showcasing the distribution and aggregates
of owner counts across categories.

### Updated
- Raw sources and source documentation were standardized, with stable source
names and Google Drive download support added to the loader. Kaggle is no longer
used as a source.
- The main pipeline now orchestrates loading, raw checks, merging, integration
testing, classification, and visualization, with options to skip preparation
or run only visualization.
- Integration conflict checks now use explicitly chosen columns, and notebook
workflows for merging and classification were reorganized and refreshed.
- A decision charter and supporting project, data-contract, storage,
exclusions, and risk documentation clarifications.

### Fixed
- Corrected `uv run` invocation/configuration behavior.
- Raw source/checksum validation now reports mismatches and can fail as an
expected structural or data-integrity check rather than copying over a
baseline silently.

## Version 0.1.0

This project has moved from a minimal repository skeleton to a more structured data-analysis workflow centered on a clear research question and reproducible data acquisition.

### Added
- AI_USAGE, CHANGELOG.md, LICENSE.txt, NOTICE, and other `docs`.
- A dataset loading pipeline in `src/load.py` that reads source definitions from
`datasets/raw/sourcelist.txt` and downloads datasets into the raw data area.
- Per-dataset JSON metadata file recording source reference, SHA-256 hash,
retrieval and profiling timestamps, dimensions, column names and types,
missingness, and release-date coverage.
- An integration script and test that summarizes dataset overlap,
unmatched keys, duplicates, and conflicts, with saved results checked
against a baseline for reproducibility.
- Raw dataset documentation in `datasets/raw/README.md`.
- `docs/exclusions_and_preference.md` with reasons why some data choices were made.
- `src/pipeline.py` with complete run pipeline included.
Running manually still possible.

### Updated
- The project charter was narrowed to a single, decision-oriented question
focused on a specific segment of the Steam PC gaming market.
- The dataset documentation was simplified and clarified to emphasize
provenance, terms, and the practical constraints of working with public
gaming datasets.
- Metadata profiling now handles nested JSON values during duplicate checks,
records a distinct `column_count` alongside the `columns` list, and transposes
wide tables before profiling.
- Repository documentation was tightened to make the project easier to follow.

Many changes were made to reflect the feedback received. Please review with care.

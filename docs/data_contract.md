# Data contract

| Contract | Specification | Notes |
| --- | --- |
| Datasets | Analysis-ready union of the FronkonGames and Hubert snapshots. | |
| Grain | One row per Steam game. | |
| Key | Unique Steam `app_id`. | Guaranteed unique. No duplicates found when analyzed. |
| AppID validity | AppIDs are trusted as supplied by the Steam/SteamSpy source data. | Not independently validated against Steam. Presence and uniqueness are checked separately. |
| Population | Steam PC games; RPG genre are to be analyzed. | |
| Period | Release years 2016-2026; source snapshots are point-in-time. | Periods are in metadata. |
| Source precedence | Prefer FronkonGames values; use Hubert to fill missing values. | see [exclusions](exclusions_and_preference.md) |
| `app_id` | Integer Steam AppID; required and unique. | |
| `release_date` | UTC date; required for period eligibility. | |
| `genres` -> `genres_names`, `categories`, `tags` | Parsed lists of source labels. | |
| `estimated_owners` | Numeric lower-bound estimate from an owner range. | |
| Game mode | MMO, then co-op, then single-player; exclude unclear labels. | All RPGs. |
| High reach | At least 30,000 estimated owners. | |
| Missing estimates | Exclude them from reach-rate denominators. | |
| Duplicate counts | Calculated in `src/merge.py`. | |
| Refresh | Fixed snapshots; no scheduled refresh. | No need for too up-to-date info. |
| Owner | Project analyst. | Me. |
| Validation | Check source structure, snapshot hashes, and integration baseline. | All are included in tests and checks in `src` directory. |

Analysis definitions are specified in the [project charter](project_charter.txt)
and decision rules are in [decision charter](decision_charter.md).
Source-specific metadata and origins are described in the
[raw data documentation](../datasets/raw/README.md).

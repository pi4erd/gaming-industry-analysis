# Data contract

| Contract | Specification | Notes |
| --- | --- |
| Datasets | Analysis-ready union of the FronkonGames and Hubert snapshots. | |
| Grain | One row per Steam app (games can have multiple apps). | |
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
| Usable owner estimate | At least 30,000 estimated owners. | |
| High reach | Owner estimate that is higher or equal to 80th percentile out of used games | |
| Missing estimates | Exclude them from reach-rate denominators. | |
| Duplicate counts | Calculated in `src/merge.py`. | |
| Refresh | Fixed snapshots; no scheduled refresh. | No need for too up-to-date info. |
| Owner | Project analyst. | Me. |
| Validation | Check source structure, snapshot hashes, and integration baseline. | All are included in tests and checks in `src` directory. |

Analysis definitions are specified in the [project charter](project_charter.txt)
and decision rules are in [decision charter](decision_charter.md).
Source-specific metadata and origins are described in the
[raw data documentation](../datasets/raw/README.md).

## Game Classification

### Overview

Games are classified into 3 types: MMO, Single-player + Co-op, and Single-player.
The reason for this classification is from project charter and some analysis,
briefly outlined below.

The analysis in [this notebook](../notebooks/02_classification_and_counts.ipynb)
has information about the exact classification, but the overview is this:
 - Genre: RPG, Category: MMO - games that have technical capabilities of an MMO
 and have a genre of RPG. Games that are community-tagged MMORPG don't count towards this
 classification because there is no developer-defined genres for both MMO and RPG
 together.
 - Genre: RPG, Category: Single-player + Co-op - games that do not have MMO
 capability but have multiplayer capability for Co-op gaming. Other multiplayer
 classification are not considered, as per [decision charter](decision_charter.md)
 and [project charter](project_charter.md).
 - Genre: RPG, Category: Single-player only - games that do not have multiplayer
 capability and are only played in single-player.

The analysis in the [notebook](../notebooks/02_classification_and_counts.ipynb)
contains the small visualization for different classification to get the idea
of the counts and average estimated reach of a category.

### Implementation

The dataset provides 3 columns for classifying data: `genres` or `genres_names`,
`categories`, and `tags`.

Genres are developer-defined and are assumed to be
the most reliable, therefore used as a primary filtering criterion.

Categories do not define all aspects of the game, only some specific things like
whether the game has Multi-player or Single-player elements, controller support,
etc. These will be used to classify the games based on technological content.

Tags are community-driven, therefore least reliable, but most granular and
sometimes representative. Because tags can be voted on freely, unrepresentative
tags must be excluded. Therefore, only the top 5 tags will be chosen, as that's
how many tags appear on Steam games' pages. Only use these if no other data is
available.

## Notes

 - The AppID is specific to "Steam App," not necessarily to any separate game.
 It is possible to think about each "App" as a store entry with its tags and
 content. For analysis, this means that every entry in final analysis needs
 to be a game, not a DLC or a soundtrack.
 However, the number of DLCs and soundracks was marginally lower than actual
 games (4 vs 100_000) so I consider this an insignificant factor.

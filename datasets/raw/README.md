# Raw data sources

Files are downloaded from [sourcelist.txt](sourcelist.txt) by `src/load.py`;
they are not committed. Source pages and terms were checked on 2026-11-03.
The loader writes a metadata file for each selected dataset alongside
the raw data. For example, `games.json` produces `games.meta.json`, and
`steam_games.csv` produces `steam_games.meta.json`. Each meta file is JSON with a
top-level `datasets` object keyed by the raw file's relative path.

| Source and selected file | Grain and period | Update |
| --- | --- | --- |
| [FronkonGames Steam Games Dataset](https://www.kaggle.com/datasets/fronkongames/steam-games-dataset), `games.json` | One published Steam game per AppID. Current catalogue snapshot; release-date min/max must be measured from the downloaded file. | Weekly |
| [Hubert Sidorowicz Steam Games Dataset](https://www.kaggle.com/datasets/hubertsidorowicz/steam-games-dataset-daily-updates), `steam_games.csv` | One game per `app_id`. Current catalogue snapshot; release-date min/max must be measured from the downloaded file. | Daily |

The first source combines Steam and SteamSpy data and excludes DLC and other
non-game products. The second combines public-source metadata and includes
player statistics and aggregate review counts. Both provide owner estimates;
these are not verified sales or active-player counts. Each file is a snapshot,
not a time series.

## License and terms

Kaggle labels both datasets MIT and links to the
[MIT license](https://www.mit.edu/~amini/LICENSE.md), which requires keeping
its copyright and permission notices and provides the data/software as-is.
The notice names Mark Otto (2013) and Andrew Fong (2017). The first source's
[scraper repository](https://github.com/FronkonGames/Steam-Games-Scraper/blob/main/LICENSE.md)
also has an MIT notice, naming Martin Bustos (2022). Keep applicable notices
when redistributing. These dataset labels do not replace third-party terms.

The first source uses the Steam Web API and SteamSpy. Valve's
[API terms](https://steamcommunity.com/dev/apiterms) restrict use of Steam
data and state a 100,000-call daily limit. SteamSpy's
[method notes](https://steamspy.com/about) say owner counts are estimates and
warn against trusting values below 30,000. Recheck terms before external
distribution.

## Privacy and profiling

The selected files are game-level, not player-level. The first source may
include support email addresses and free-text descriptions; exclude contact
fields and unnecessary text. The second source's separate reviews file is not
selected; review text can contain identifying details.

For each retrieved snapshot, profile rows, columns, types, missing values,
duplicate rows and IDs, and the observed release-date range. These counts and
dates are specific to the downloaded version and are not listed here because
the files have not yet been profiled.

## Metadata structure

- One JSON file per selected dataset, named from the raw
filename stem with a `.meta.json` suffix.
- **`datasets`:** top-level object containing entries keyed by each raw file's
path relative to the raw data directory.
- **`source`:** source reference from `sourcelist.txt`.
- **`sha256`:** SHA-256 hash of the exact downloaded file bytes.
- **`retrieved_at`:** retrieval timestamp, or `null` when the retrieval date
is unknown.
- **`profiled_at`:** timestamp when the metadata profile was generated.
- **`rows` and `column_count`:** dimensions of the table being profiled.
- **`columns`:** list of column names.
- **`types`:** mapping from column name to pandas dtype.
- **`missingness`:** mapping from each column to its null count and percentage.
- **`duplicate_rows`:** count of repeated full rows.
- **`id_column`:** detected AppID or game ID column, if present.
- **`duplicate_id_rows`:** count of rows whose detected ID appears more than
once, or `null` when no supported ID column is found.
- **`period_coverage`:** detected release-date column, minimum and maximum
valid dates, and valid-date count; `null` when no matching column is found.
- **`transposed`:** whether the loader transposed the table before profiling.
This field is used because the data returned sometimes comes in column-data format,
not in row-data format that is usually expected.

### Notes

- A retrieval timestamp is set when the loader downloads the file. If a file
already exists and its hash matches the previous metadata entry, its previous
retrieval timestamp is retained. Otherwise its retrieval timestamp is
`null`; the loader cannot infer when an existing file was obtained.
- The loader transposes a table when its initial column count exceeds its row
count. The profile's dimensions, columns, types, and other statistics then
describe the transposed table.
- Nested JSON values are normalized for duplicate checks.
- The current loader records the Kaggle source reference but not the Kaggle
dataset version.

# Raw data sources

Files are downloaded from [sourcelist.txt](sourcelist.txt) by `src/load.py`;
they are not committed. Source pages and terms were checked on 2026-11-03.
Record the actual download date, Kaggle version, and file hash when retrieving
each snapshot.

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
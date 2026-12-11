# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only
# This is taken from 01_data_merging.ipynb
# Merges and saves the final dataset into processed directory
# Also produces conflict and duplicates information along the way

import json
import pathlib as pl

import numpy as np
import pandas as pd


def map_estimated_owners(ea: str):
    # this thing parses based onn unique values in the dataset
    if ea == '0 - 0':
        # estimate as NaN because Fronkon Games dataset classifies 0 - 0 as
        # missing `extra` information. Refer to
        # https://github.com/FronkonGames/Steam-Games-Scraper/blob/main/SteamGamesScraper.py#L422
        return np.nan
    if '..' in ea:
        return int(ea.split(' .. ')[0].replace(',', ''))
    elif '-' in ea:
        return int(ea.split(' - ')[0])
    else:
        raise ValueError("Invalid estimated owners")


def map_json(string: str):
    return json.loads(string)


def main():
    project_dir = pl.Path(__file__).resolve().parents[1]
    raw_dir = project_dir / "datasets" / "raw"
    processed_dir = project_dir / "datasets" / "processed"

    print("Loading datasets (may take a while)...")
    df_games = pd.read_json(raw_dir / "fronkongames.json").transpose()

    df_games_daily = pd.read_csv(raw_dir / "hubert.csv", low_memory=False)
    
    print('Loaded datasets')

    # find important duplicates of the dataset
    dups_mask1 = df_games.duplicated(['name'], keep=False) | df_games.index.duplicated(keep=False)
    dups_mask2 = df_games_daily.duplicated(['name', 'app_id'], keep=False)

    df_games.loc[dups_mask1].sort_values('name').to_csv(processed_dir / "duplicates_raw_games.csv")
    df_games_daily.loc[dups_mask2].sort_values(['name', 'app_id']).to_csv(processed_dir / "duplicates_raw_games_daily.csv")
    print('Saved duplicated rows')

    # Change some of dataset's columns into more appropriate types for analysis
    # and joining
    df_games_daily_processed = df_games_daily.copy()
    df_games_processed = df_games.copy()

    # MOST EXPENSIVE. RUN SPARINGLY
    # only most potentially useful stuff parsed here, not all columns
    df_games_processed['estimated_owners'] = df_games.estimated_owners.map(
        map_estimated_owners
    )
    df_games_processed['release_date'] = df_games.release_date.astype('datetime64[s, UTC]')

    df_games_daily_processed['release_date'] = df_games_daily.release_date.astype('datetime64[s, UTC]')
    df_games_daily_processed['developers'] = df_games_daily.developers.map(map_json)
    df_games_daily_processed['publishers'] = df_games_daily.publishers.map(map_json)
    df_games_daily_processed['genres'] = df_games_daily.genres.map(map_json)
    df_games_daily_processed['categories'] = df_games_daily.categories.map(map_json)
    df_games_daily_processed['estimated_owners'] = df_games_daily.estimated_owners.map(
        map_estimated_owners
    )
    df_games_daily_processed['tags'] = df_games_daily.tags.map(map_json)

    df_games_daily_processed['genres_names'] = df_games_daily.genres.map(
        lambda x:
            [
                d.get('description')
                if isinstance(d, dict) else d
                for d in map_json(x)
            ]
            if isinstance(x, str) else np.nan
    )
    df_games_processed['genres_names'] = df_games.genres # for compatibility

    # short aliases

    # also set index to app_id because it will be useful later
    df1 = df_games_daily_processed.set_index('app_id')
    df2 = df_games_processed

    # find out the conflicts on the chosen columns
    chosen_columns = [
        'genres', 'genres_names', 'tags', 'categories',
        'name', 'estimated_owners',
    ]

    common_cols = df1.columns.intersection(df2.columns)
    common_idx = df1.index.intersection(df2.index)

    df1c = df1.loc[common_idx, common_cols]
    df2c = df2.loc[common_idx, common_cols]

    records = []
    for col in chosen_columns:
        m = df1c[col].notna() & df2c[col].notna() & (df1c[col].astype(str) != df2c[col].astype(str))
        records.append(pd.DataFrame({
            "app_id": common_idx[m],
            "column": col,
            "df1": df1c.loc[m, col].values,
            "df2": df2c.loc[m, col].values,
        }))

    conflicts = pd.concat(records, ignore_index=True)

    conflict_counts = conflicts.groupby('column').size().sort_values(ascending=False)
    df_conflicts = pd.DataFrame(conflict_counts, columns=['count'])
    df_conflicts.to_csv(processed_dir / 'conflict_counts.csv')
    print("Saved conflicts info")

    df_joined = df2.combine_first(df1)
    
    path_df_joined = processed_dir / 'merged.json'
    df_joined.to_json(path_df_joined, date_format='iso')

    print("Integration complete!")
    print(f"Saved merged dataframe into {path_df_joined}.")
    print(f"Saved conflict and duplicates information into {processed_dir}.")


if __name__ == "__main__":
    main()

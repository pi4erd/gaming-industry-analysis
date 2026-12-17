# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

# Classification and count analysis extracted from
# notebooks/02_classification_and_counts.ipynb.

import pathlib as pl

import matplotlib.pyplot as plt
import pandas as pd


PROCESSED_DIR = pl.Path("datasets/processed/")
if not PROCESSED_DIR.exists():
    raise FileNotFoundError(PROCESSED_DIR)

PLAYING_CATEGORIES = {"Single-player", "Multi-player", "Co-op", "MMO"}
COOP_TYPES = {"Shared/Split Screen Co-op", "LAN Co-op", "Online Co-op"}
PVP_TYPES = {"Shared/Split Screen PvP", "LAN PvP", "Online PvP"}


def _labels(value) -> set:
    if isinstance(value, (list, tuple, set)):
        return set(value)
    if isinstance(value, str):
        return {value}
    return set()


def load_merged():
    df = pd.read_json(PROCESSED_DIR / "merged.json")
    df["release_date"] = df["release_date"].astype("datetime64[s, UTC]")
    return df


# apply data contract
def filter_usable(df: pd.DataFrame):
    return df.loc[
        (df["estimated_owners"] > 30000)
        & (df["release_date"] >= pd.Timestamp("2016-01-01", tz="UTC"))
    ]


def classify_rpgs(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    rpg_mask = df["genres_names"].apply(lambda values: "RPG" in _labels(values))
    df_rpgs = df.loc[rpg_mask]

    mmo_mask = df_rpgs["categories"].apply(lambda values: "MMO" in _labels(values))
    df_mmos = df_rpgs.loc[mmo_mask]
    df_not_mmo = df_rpgs.loc[~mmo_mask]

    no_cats_mask = df_not_mmo["categories"].apply(
        lambda values: PLAYING_CATEGORIES.isdisjoint(_labels(values))
    )
    no_sp_coop_mask = df_not_mmo["categories"].apply(
        lambda values: "Single-player" not in _labels(values)
        and "Co-op" in _labels(values)
    )
    mmo_not_mmo_mask = df_not_mmo["tags"].apply(
        lambda values: "MMORPG" in _labels(values)
    )
    no_coop_sp_mp_mask = df_not_mmo["categories"].apply(
        lambda values: {"Single-player", "Multi-player"}.issubset(_labels(values))
        and "Co-op" not in _labels(values)
    )

    exclusion_mask = (
        no_cats_mask
        | no_sp_coop_mask
        | mmo_not_mmo_mask
        | no_coop_sp_mp_mask
    )
    df_not_mmo_cleaned = df_not_mmo.loc[~exclusion_mask]
    df_not_mmo_excluded = df_not_mmo.loc[exclusion_mask]

    coop_sp_both_mask = df_not_mmo_cleaned["categories"].apply(
        lambda values: {"Single-player", "Co-op"}.issubset(_labels(values))
    )
    sp_only_mask = df_not_mmo_cleaned["categories"].apply(
        lambda values: {"Co-op", "Multi-player"}.isdisjoint(_labels(values))
        and "Single-player" in _labels(values)
    )

    df_mmo_rpgs = df_mmos
    df_sp_coop_both = df_not_mmo_cleaned.loc[coop_sp_both_mask]
    df_sp_only = df_not_mmo_cleaned.loc[sp_only_mask]
    df_multiplayer_only = df_not_mmo_cleaned.loc[
        ~(coop_sp_both_mask | sp_only_mask)
    ]

    classified = pd.concat([df_mmo_rpgs, df_sp_coop_both, df_sp_only])
    df_total_excluded = df_rpgs.loc[
        df_not_mmo_excluded.index.union(df_multiplayer_only.index)
    ]

    result = {
        "rpgs": df_rpgs,
        "mmo_rpgs": df_mmo_rpgs,
        "sp_coop_both": df_sp_coop_both,
        "sp_only": df_sp_only,
        "multiplayer_only": df_multiplayer_only,
        "not_mmo_excluded": df_not_mmo_excluded,
        "total_excluded": df_total_excluded,
        "classified": classified,
    }
    return result


def main():
    print("Loading tables...")
    df_merged = load_merged()

    print("Loaded. Filtering and classifying...")
    df_usable = filter_usable(df_merged)
    tables = classify_rpgs(df_usable)

    print(f"Usable games count: {len(df_usable)}")
    print(f"RPGs count: {len(tables['rpgs'])}")
    print(f"MMO RPGs count: {len(tables['mmo_rpgs'])}")
    print(f"Single-player + Co-op games: {len(tables['sp_coop_both'])}")
    print(f"Single-player only games: {len(tables['sp_only'])}")
    print(f"Multi-player only games (excluded): {len(tables['multiplayer_only'])}")
    print(f"Total excluded: {len(tables['total_excluded'])}")

    # save the only that are of interest
    tables['mmo_rpgs'].to_json(PROCESSED_DIR / "rpgs_mmo.json", date_format="iso")
    tables['sp_coop_both'].to_json(PROCESSED_DIR / "rpgs_sp_coop_both.json", date_format="iso")
    tables['sp_only'].to_json(PROCESSED_DIR / "rpgs_sp_only.json", date_format="iso")
    
    # save this for visualization purposes
    tables['total_excluded'].to_json(PROCESSED_DIR / "rpgs_excluded.json", date_format="iso")
    
    print(f"Tables created in {PROCESSED_DIR}. Use visualize.py for reports.")


if __name__ == "__main__":
    main()

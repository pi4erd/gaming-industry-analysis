# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

import json
import pathlib as pl

import pandas as pd


PROJECT_DIR = pl.Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "datasets" / "raw"
PROCESSED_DIR = PROJECT_DIR / "datasets" / "processed"
CHECK_DIR = PROJECT_DIR / "datasets" / "check"
SUMMARY_FILENAME = "integration_summary.json"
UNMATCHED_SAMPLE_SIZE = 10
TOP_CONFLICT_COLUMNS = 5


def _read_duplicate_report(path: pl.Path, key_column: str) -> pd.DataFrame:
    if key_column == "Unnamed: 0":
        usecols = [key_column, "name"]
        return pd.read_csv(path, usecols=usecols, index_col=key_column)
    return pd.read_csv(path, usecols=[key_column, "name"])


def _print_unmatched(label: str, keys: set[object]) -> None:
    samples = sorted((str(key) for key in keys))[:UNMATCHED_SAMPLE_SIZE]
    print(f"  Unmatched {label}: {len(keys):,}")
    if samples:
        print(f"    Sample (up to {UNMATCHED_SAMPLE_SIZE}): {', '.join(samples)}")


def _check_summary(summary: dict[str, object], summary_file: pl.Path) -> bool:
    check_file = CHECK_DIR / SUMMARY_FILENAME
    
    if not check_file.exists():
        CHECK_DIR.mkdir(parents=True, exist_ok=True)
        check_file.write_text(summary_file.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"No {check_file.name} is found in {CHECK_DIR}. Saved current values as baseline.")
        print("Next time these values will be checked against the baseline.")
        return True

    expected_summary = json.loads(check_file.read_text(encoding="utf-8"))
    missing = object()

    def compare_values(current: object, expected: object, field: str) -> bool:
        if expected is missing:
            print(f"WARN: value of {field} is missing in {check_file}. Outdated?")
            return True
        if isinstance(current, dict):
            if not isinstance(expected, dict):
                print(f"{summary_file}: check failed for field '{field}' "
                      "(integration summary structure changed).")
                return False
            
            passed = True
            
            for key, value in current.items():
                child_field = f"{field}.{key}" if field else key
                passed = compare_values(value, expected.get(key, missing), child_field) and passed
            
            return passed
        if current != expected:
            print(
                f"{summary_file}: check failed for field '{field}' "
                f"(got {current}, but {expected} was expected)."
            )
            return False
        return True

    if not isinstance(expected_summary, dict):
        print(f"{check_file}: check failed because the integration baseline is not a JSON object.")
        return False

    passed = compare_values(summary, expected_summary, "")
    if passed:
        print(f"{summary_file}: all integration checks passed.")
    else:
        print(f"{summary_file}: one or more integration checks failed.")
    return passed


def main():
    source_files = [
        RAW_DIR / "fronkongames.json",
        RAW_DIR / "hubert.csv",
        PROCESSED_DIR / "merged.json",
        PROCESSED_DIR / "duplicates_raw_games.csv",
        PROCESSED_DIR / "duplicates_raw_games_daily.csv",
        PROCESSED_DIR / "conflict_counts.csv",
    ]
    missing_files = [path for path in source_files if not path.is_file()]
    if missing_files:
        missing_list = "\n".join(f"  {path}" for path in missing_files)
        raise FileNotFoundError(f"Required integration-test reports or sources are missing:\n{missing_list}")

    games = pd.read_json(RAW_DIR / "fronkongames.json").transpose()
    daily_keys = pd.read_csv(RAW_DIR / "hubert.csv", usecols=["app_id"])["app_id"]

    games_keys = set(games.index)
    daily_key_set = set(daily_keys.dropna())
    matched_keys = games_keys & daily_key_set
    unmatched_games = games_keys - daily_key_set
    unmatched_daily = daily_key_set - games_keys
    all_keys = games_keys | daily_key_set
    
    df_merged = pd.read_json(PROCESSED_DIR / 'merged.json')

    print("Source counts:")
    print(f"  Fronkongames rows: {len(games):,} ({len(games_keys):,} distinct keys)")
    print(f"  Hubert rows: {len(daily_keys):,} ({len(daily_key_set):,} distinct keys)")
    print("Post-integration:")
    print(f"   Row count: {len(df_merged):,}")
    print("Key integration:")
    print(f"  Matched keys: {len(matched_keys):,}")
    print(f"  Match rate (matched / distinct-key union): {len(matched_keys) / len(all_keys):.2%}")
    print(f"  Expected merged distinct keys (union): {len(all_keys):,}")
    _print_unmatched("Fronkongames keys", unmatched_games)
    _print_unmatched("Hubert keys", unmatched_daily)

    games_duplicates = _read_duplicate_report(
        PROCESSED_DIR / "duplicates_raw_games.csv", "Unnamed: 0"
    )
    daily_duplicates = _read_duplicate_report(
        PROCESSED_DIR / "duplicates_raw_games_daily.csv", "app_id"
    )
    
    print("Duplicate reports:")
    print(
        f"  Fronkongames: {len(games_duplicates):,} rows, "
        f"{games_duplicates.index.nunique():,} distinct keys, "
        f"{games_duplicates['name'].nunique():,} distinct names"
    )
    print(
        f"  Hubert: {len(daily_duplicates):,} rows, "
        f"{daily_duplicates['app_id'].nunique():,} distinct keys, "
        f"{daily_duplicates['name'].nunique():,} distinct names"
    )

    conflict_counts = pd.read_csv(PROCESSED_DIR / "conflict_counts.csv")
    required_columns = {"column", "count"}
    
    if not required_columns.issubset(conflict_counts.columns):
        raise ValueError("conflict_counts.csv must contain 'column' and 'count' columns")
    
    conflict_counts["count"] = pd.to_numeric(conflict_counts["count"], errors="raise")
    conflict_counts = conflict_counts.sort_values("count", ascending=False)
    
    print("Conflict report:")
    print(f"  Conflicting values: {int(conflict_counts['count'].sum()):,}")
    print(f"  Columns with conflicts: {len(conflict_counts):,}")
    for row in conflict_counts.head(TOP_CONFLICT_COLUMNS).itertuples(index=False):
        print(f"  {row[0]}: {int(row[1]):,}")

    summary = {
        "source_counts": {
            "fronkongames_rows": len(games),
            "fronkongames_distinct_keys": len(games_keys),
            "hubert_rows": len(daily_keys),
            "hubert_distinct_keys": len(daily_key_set),
        },
        "key_integration": {
            "matched_keys": len(matched_keys),
            "match_rate_matched_over_distinct_key_union": len(matched_keys) / len(all_keys),
            "expected_merged_distinct_keys": len(all_keys),
            "unmatched_fronkongames_keys": {
                "count": len(unmatched_games),
                "sample": sorted(str(key) for key in unmatched_games)[:UNMATCHED_SAMPLE_SIZE],
            },
            "unmatched_hubert_keys": {
                "count": len(unmatched_daily),
                "sample": sorted(str(key) for key in unmatched_daily)[:UNMATCHED_SAMPLE_SIZE],
            },
        },
        "duplicate_reports": {
            "fronkongames": {
                "rows": len(games_duplicates),
                "distinct_keys": games_duplicates.index.nunique(),
                "distinct_names": games_duplicates["name"].nunique(),
            },
            "hubert": {
                "rows": len(daily_duplicates),
                "distinct_keys": daily_duplicates["app_id"].nunique(),
                "distinct_names": daily_duplicates["name"].nunique(),
            },
        },
        "conflicts": {
            "total_conflicting_values": int(conflict_counts["count"].sum()),
            "columns_with_conflicts": len(conflict_counts),
            "top_columns": [
                {"column": str(row[0]), "count": int(row[1])}
                for row in conflict_counts.head(TOP_CONFLICT_COLUMNS).itertuples(index=False)
            ],
        },
    }
    summary_file = PROCESSED_DIR / SUMMARY_FILENAME
    summary_file.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Saved integration summary values to {summary_file}.")

    if not _check_summary(summary, summary_file):
        raise SystemExit(1)


if __name__ == '__main__':
    main()

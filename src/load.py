# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

from dotenv import load_dotenv
from typing import Any
import kagglehub
import pandas as pd

import re
import datetime as dt
import hashlib
import json
import pathlib as pl
import os
import urllib.parse


def _download_kaggle_dataset(source: str, target_dir: pl.Path) -> tuple[pl.Path | None, bool]:
    # the ? is used to select a specific file from the dataset
    # must be included in the format
    dataset, _, query = source.partition("?")
    dataset_parts = dataset.strip("/").split("/")
    if len(dataset_parts) != 2 or any(part in ("", ".", "..") for part in dataset_parts):
        raise ValueError(f"Invalid Kaggle dataset reference: {source}")

    selected_files = urllib.parse.parse_qs(query).get("select", [])
    if len(selected_files) > 1:
        raise ValueError(f"Only one 'select' file is supported per source: {source}")

    selected_file = selected_files[0] if selected_files else None
    if selected_file:
        selected_path = pl.PurePosixPath(selected_file)
        if selected_path.is_absolute() or ".." in selected_path.parts:
            raise ValueError(f"Invalid selected file path: {selected_file}")
        existing_file = target_dir.joinpath(*selected_path.parts)
        if existing_file.is_file():
            print(f"Already downloaded; skipping: {existing_file}")
            return existing_file, False

    if not os.environ.get("KAGGLE_API_TOKEN"):
        raise RuntimeError("KAGGLE_API_TOKEN is required to download Kaggle datasets.")

    kagglehub.dataset_download(
        "/".join(dataset_parts),
        path=selected_file,
        output_dir=str(target_dir),
        force_download=True,
    )
    if not selected_file:
        return None, True

    downloaded_file = target_dir.joinpath(*pl.PurePosixPath(selected_file).parts)
    if not downloaded_file.is_file():
        raise FileNotFoundError(f"Downloaded dataset file not found: {downloaded_file}")
    return downloaded_file, True


def _make_hashable(value):
    """Make a value hashable for use in duplicate detection.
    Normalizes dicts, lists, tuples, and sets into a hashable form (tuple of sorted items).

    Used for duplicate detection in dataframes with unhashable types (like dicts or lists)
    in object columns.
    """
    if isinstance(value, dict):
        # sort to make it consistent
        return tuple(sorted((str(key), _make_hashable(item)) for key, item in value.items()))
    if isinstance(value, (list, tuple)):
        return tuple(_make_hashable(item) for item in value)
    if isinstance(value, set):
        return tuple(sorted((_make_hashable(item) for item in value), key=repr))
    return value


def _profile_dataset(dataset_file: pl.Path) -> dict[str, object]:
    if dataset_file.suffix.lower() == ".csv":
        dataframe = pd.read_csv(dataset_file)
    elif dataset_file.suffix.lower() == ".json":
        dataframe = pd.read_json(dataset_file)
    else:
        raise ValueError(f"Unsupported dataset format: {dataset_file.suffix}")
    
    row_count = len(dataframe)
    column_count = len(dataframe.columns)

    # some data is in column-data format, i.e. generally has rows as shape of the data
    # this ensures we use columns as the shape of the data, and rows as data points
    # NOTE: might not work for some datasets, so a manual switch might be required
    transposed = column_count > row_count
    if transposed:
        dataframe = dataframe.transpose()

    potential_release_date_columns = [
        column
        for column in dataframe.columns
        if re.search( # search for release date column using regex, heuristic
            r"release.*date|date.*release",
            str(column),
            re.IGNORECASE
        ) is not None
    ]

    # first or None if doesn't exist
    release_date_column = potential_release_date_columns[0] \
        if potential_release_date_columns else None

    if release_date_column is not None:
        release_dates = pd.to_datetime(dataframe[release_date_column], errors="coerce", utc=True)
        valid_release_dates = release_dates.dropna()
        period_coverage = {
            "column": str(release_date_column),
            "start": valid_release_dates.min().isoformat() if not valid_release_dates.empty else None,
            "end": valid_release_dates.max().isoformat() if not valid_release_dates.empty else None,
            "valid_dates": int(valid_release_dates.size),
        }
    else:
        period_coverage = None

    potential_game_id_columns = [
        column for column in dataframe.columns if re.search(
            r"app.*id|id.*app|game.*id|id.*game",
            str(column),
            re.IGNORECASE
        )
    ]

    id_column = potential_game_id_columns[0] \
        if potential_game_id_columns else None
    
    missing_values = dataframe.isna().sum(axis=0).tolist()

    duplicate_check = dataframe.copy()
    for column in dataframe.select_dtypes(include=["object", "str"]).columns:
        duplicate_check[column] = dataframe[column].map(_make_hashable)

    return {
        "row_count": int(len(dataframe)),
        "column_count": int(len(dataframe.columns)),
        "transposed": transposed,
        "columns": [str(column) for column in dataframe.columns],
        "types": {str(column): str(dtype) for column, dtype in dataframe.dtypes.items()},
        "missingness": {
            str(column): {
                "count": int(missing_count),
                "percent": float(missing_count / len(dataframe) * 100) if len(dataframe) else 0.0,
            }
            for column, missing_count in zip(dataframe.columns, missing_values)
        },
        "duplicate_rows": int(duplicate_check.duplicated().sum()),
        "id_column": str(id_column) if id_column is not None else None,
        "duplicate_id_rows": int(duplicate_check[id_column].duplicated(keep=False).sum()) if id_column is not None else None,
        "period_coverage": period_coverage,
    }


def _save_metadata(dataset_file: pl.Path, source: str, raw_dir: pl.Path, retrieved_at: str | None) -> None:
    print("Generating metadata for dataset:", dataset_file)

    stem = dataset_file.stem
    metadata_file = raw_dir / (stem + '.meta.json')

    metadata = json.loads(metadata_file.read_text(encoding="utf-8")) \
        if metadata_file.exists() else {}
    
    hasher = hashlib.sha256()
    with dataset_file.open("rb") as dataset_stream:
        for chunk in iter(lambda: dataset_stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    file_hash = hasher.hexdigest()

    if retrieved_at is None and metadata.get("sha256") == file_hash:
        retrieved_at = metadata.get("retrieved_at")

    metadata = {
        "source": source,
        "n_bytes": os.path.getsize(dataset_file),
        "sha256": file_hash,
        "retrieved_at": retrieved_at,
        "profiled_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        **_profile_dataset(dataset_file),
    }
    metadata_file.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def main():
    _ = load_dotenv()

    dataset_raw_dir = pl.Path(os.environ.get("DOWNLOAD_DIRECTORY") or "datasets/raw/")

    if not dataset_raw_dir.exists():
        raise FileNotFoundError("Dataset raw directory doesn't exist!")

    sourcelist = dataset_raw_dir / "sourcelist.txt"

    with sourcelist.open("r", encoding="utf-8") as source_file:
        for line_number, line in enumerate(source_file, start=1):
            entry = line.strip()
            if not entry or entry.startswith("#"):
                continue
            if ":" not in entry:
                raise ValueError(f"Invalid source on line {line_number}: expected 'type:source'.")

            source_type, source = entry.split(":", maxsplit=1)
            print(f"Loading dataset '{source_type}': {source}")

            match source_type:
                case "kaggle":
                    dataset_file, downloaded = _download_kaggle_dataset(source, dataset_raw_dir)
                    if dataset_file is not None:
                        retrieved_at = dt.datetime.now(dt.timezone.utc).isoformat() \
                            if downloaded else None
                        _save_metadata(dataset_file, entry, dataset_raw_dir, retrieved_at)
                case _:
                    raise NotImplementedError(f"Source type {source_type} not implemented.")


if __name__ == "__main__":
    main()

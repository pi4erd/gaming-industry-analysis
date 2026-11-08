# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

from dotenv import load_dotenv
from operator import itemgetter
import gdown
import pandas as pd

import re
import datetime as dt
import hashlib
import json
import pathlib as pl
import os
import urllib.parse
import zipfile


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
        "id_column": str(id_column) if id_column is not None else None,
        "period_coverage": period_coverage,
    }


def _save_metadata(
    dataset_file: pl.Path,
    source: str,
    raw_dir: pl.Path,
    retrieved_at: dt.datetime | str | None
) -> dict:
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

    if isinstance(retrieved_at, dt.datetime):
        retrieved_at = retrieved_at.isoformat()

    metadata = {
        "source": source,
        "n_bytes": os.path.getsize(dataset_file),
        "sha256": file_hash,
        "retrieved_at": retrieved_at,
        "profiled_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        **_profile_dataset(dataset_file),
    }
    metadata_file.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    
    return metadata


def _save_checksum(file: pl.Path, checksums: dict[str, str]):
    with open(file, 'w') as f:
        # Sort is important for consistent comparison results in src/check_raw.py
        checksums_list = sorted(
            checksums.items(),
            key=itemgetter(0)
        )
        
        for filename, csum in checksums_list:
            f.write(f"{csum}  {filename}\n")


def _download_google(file: pl.Path, url: str) -> pl.Path:
    _ = gdown.download(url, str(file))

    if not file.exists():
        raise RuntimeError("File failed to download!")
    
    return file


def unzip(file: pl.Path, member: str | None=None) -> pl.Path:
    with zipfile.ZipFile(file) as z:
        names = z.namelist()
        if len(names) == 0:
            raise ValueError("Zip file empty.")

        if not member:
            if len(names) != 1:
                raise ValueError(f"More than one file exists in {file}. Choose a member.")
            member = names[0]

        z.extract(member, file.parent)
        return file.parent / member


def main():
    _ = load_dotenv()

    dataset_raw_dir = pl.Path(os.environ.get("DOWNLOAD_DIRECTORY") or "datasets/raw/")

    if not dataset_raw_dir.exists():
        raise FileNotFoundError("Dataset raw directory doesn't exist!")

    sourcelist = dataset_raw_dir / "sourcelist.txt"

    checksums: dict[str, str] = {}

    with sourcelist.open("r", encoding="utf-8") as source_file:
        for line_number, line in enumerate(source_file, start=1):
            entry = line.strip()
            if not entry or entry.startswith("#"):
                continue
            if ":" not in entry:
                raise ValueError(f"Invalid source on line {line_number}: expected 'type:source'.")

            # <key>:<service>:<extension>:<url>
            # e.g. name:gdrive:zip:<url>, or name:direct:csv:<url>
            filename, service, link = line.split(':', 2)

            file = dataset_raw_dir / filename

            retrieved_at = None

            if not file.exists():
                match service:
                    case 'gdrive':
                        try:
                            file = _download_google(file, link)
                        except (gdown.FileURLRetrievalError, gdown.DownloadError) as e:
                            print(f"Failed to download source '{filename}': {e}")
                            continue
                    case _:
                        raise NotImplementedError(f"Unimplemented service {service}")
                retrieved_at = dt.datetime.now(dt.timezone.utc)
                
                print(f"{file}: downloaded and unpacked.")
            else:
                print(f"{file}: already downloaded. Skipping download.")
            
            meta = _save_metadata(
                file,
                entry,
                dataset_raw_dir,
                retrieved_at,
            )
            checksums[filename] = meta['sha256']
    
    _save_checksum(dataset_raw_dir / "CHECKSUMS.sha256", checksums)


if __name__ == "__main__":
    main()

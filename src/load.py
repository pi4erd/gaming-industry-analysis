# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

from dotenv import load_dotenv
import kagglehub

import pathlib as pl
import os
import urllib.parse


def _download_kaggle_dataset(source: str, target_dir: pl.Path) -> None:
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
            return

    if not os.environ.get("KAGGLE_API_TOKEN"):
        raise RuntimeError("KAGGLE_API_TOKEN is required to download Kaggle datasets.")

    kagglehub.dataset_download(
        "/".join(dataset_parts),
        path=selected_file,
        output_dir=str(target_dir),
        force_download=True,
    )


def main():
    load_dotenv()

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
                    _download_kaggle_dataset(source, dataset_raw_dir)
                case _:
                    raise NotImplementedError(f"Source type {source_type} not implemented.")

# SPDX-License-Identifier: AGPL-3.0-only

from dotenv import load_dotenv

import pathlib as pl
import urllib, urllib.request
import os


def main():
    load_dotenv()

    KAGGLE_API_TOKEN = os.environ.get('KAGGLE_API_TOKEN') or ""
    DATASET_RAW_DIR = pl.Path(os.environ.get('DOWNLOAD_DIRECTORY') or "datasets/raw/")

    if not DATASET_RAW_DIR.exists():
        raise FileNotFoundError("Dataset raw directory doesn't exist!")

    sourcelist = DATASET_RAW_DIR / "sourcelist.txt"

    sources = []
    with open(sourcelist, "r") as f:
        for line in f.readlines():
            parts = line.split(':')
            srctype = parts[0]
            source = ":".join(parts[1:])

            print(f"Loading dataset '{srctype}': {source}")

            match srctype:
                case _:
                    raise NotImplementedError(f"Source type {srctype} not implemented.")

# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only
#
# check_raw.py - checks raw data for match with datasets/check/*.meta.json

from typing import Any
from dotenv import load_dotenv

import hashlib
import json
import pathlib as pl
import os
import json


def _check(
    meta_file: pl.Path,
    check_file: pl.Path,
    meta: Any,
    check_meta: Any,
    field_name: str,
) -> bool:
    value = meta.get(field_name, None)
    expected = check_meta.get(field_name, None)

    if expected is None:
        # this is a soft signal to the repo owner to fix the checks
        print(f"WARN: value of {field_name} is missing in {check_file}. Outdated?")
        return True
    
    if expected != value:
        print(
            f"{meta_file}: check failed for field '{field_name}' " + 
            f"(got {value}, but {expected} was expected)."
        )
        return False
    
    return True



def main():
    _ = load_dotenv()

    dataset_raw_dir = pl.Path(os.environ.get("DOWNLOAD_DIRECTORY") or "datasets/raw/")
    check_dir = pl.Path(
        os.environ.get("DATASET_CHECK_DIR") or "datasets/check/"
    )

    if not dataset_raw_dir.exists():
        raise FileNotFoundError("Dataset raw directory doesn't exist!")
    
    all_checks_passed = True

    for item in dataset_raw_dir.iterdir():
        if item.suffix not in [".json", ".csv"]:
            continue
        
        if '.meta.json' in item.name:
            check_against = check_dir / item.name
            
            if not check_against.exists():
                print(f"No {item.name} is found in {check_dir}. Copying as standard.")
                print("Next time this will be checked against. To reset the check, remove that file.")
                item.copy(check_against)
                continue

            meta = json.loads(item.read_text("utf-8"))
            check_meta = json.loads(check_against.read_text("utf-8"))
            
            checksum_check = _check(
                item, check_against,
                meta, check_meta,
                "sha256",
            )
            col_count_check = _check(
                item, check_against,
                meta, check_meta,
                "column_count",
            )
            columns_check = _check(
                item, check_against,
                meta, check_meta,
                "columns",
            )

            # Optional checks
            # Do not include some checks because their values may vary, but doesn't influence the result
            # that much. Treat it as a warning instead.
            n_bytes_check = _check(
                item, check_against,
                meta, check_meta,
                "n_bytes",
            )

            row_count_check = _check(
                item, check_against,
                meta, check_meta,
                "row_count",
            )

            # breaking structure changes, might need to fix code if fails
            check_result = (
                col_count_check
                and columns_check
            )

            # data modifications, results might differ if fails
            optional_checks = (
                n_bytes_check
                and row_count_check
                and checksum_check
            )

            if not check_result:
                print(f"{item} failed the check!")
                print(
                    "Datasets have different structure. "
                    "Scripts may not work and may need to be updated."
                )
                all_checks_passed = False
                continue
            
            if not optional_checks:
                print(f"{item} failed the optional check.")
                print("Results may differ slightly from baseline in this repository.")
                all_checks_passed = False
                continue
            
            print(f"{item}: all checks passed.")
    
    if not all_checks_passed:
        print("FAIL: One or more checks failed.")
        exit(1)
    else:
        print("PASS: All checks passed.")

    exit(0)


if __name__ == "__main__":
    main()

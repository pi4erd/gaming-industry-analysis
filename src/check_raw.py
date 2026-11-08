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


def _check(
    meta_file: pl.Path | None,
    check_file: pl.Path | None,
    meta: Any,
    check_meta: Any,
    field_name: str,
    allow_print: bool = True
) -> bool:
    value = meta.get(field_name, None)
    expected = check_meta.get(field_name, None)

    if expected is None:
        # this is a soft signal to the repo owner to fix the checks
        if allow_print: print(f"WARN: value of {field_name} is missing in {check_file}. Outdated?")
        return True
    
    if value != expected:
        if allow_print:
            print(
                f"{meta_file}: check failed for field '{field_name}' " + 
                f"(got {value}, but {expected} was expected)."
            )
        return False
    
    return True


def _run_negative_control(check_dir: pl.Path) -> None:
    meta1 = json.loads((check_dir / 'fronkongames.meta.json').read_text("utf-8"))
    meta2 = json.loads((check_dir / 'hubert.meta.json').read_text("utf-8"))
    
    # only checksum because we *know* two files are different.
    # we assume, but this should be a check enough
    bad_checksum = _check(None, None, meta1, meta2, "sha256", False)
    
    if_true_then_fail = (
        bad_checksum
    )
    
    if if_true_then_fail:
        raise RuntimeError("FAIL: negative control test failed.")
    
    print("Negative control passed.")


def main():
    _ = load_dotenv()

    dataset_raw_dir = pl.Path(os.environ.get("DOWNLOAD_DIRECTORY") or "datasets/raw/")
    check_dir = pl.Path(
        os.environ.get("DATASET_CHECK_DIR") or "datasets/check/"
    )

    _run_negative_control(check_dir)

    if not dataset_raw_dir.exists():
        raise FileNotFoundError("Dataset raw directory doesn't exist!")
    
    all_checks_passed = True

    checksums_file = dataset_raw_dir / 'CHECKSUMS.sha256'
    check_checksums_file = check_dir / 'CHECKSUMS.sha256'
    
    if not checksums_file.exists():
        raise FileNotFoundError("CHECKSUMS.sha256 wasn't found. "
                                "Run src/load.py before this script.")
    
    if not check_checksums_file.exists():
        print(f"No {check_checksums_file} found. Copying as standard.")
        print("Next time this will be checked against. To reset the check, remove that file.")
        checksums_file.copy(check_checksums_file)
    else:
        checksums = checksums_file.read_text('utf-8')
        check_checksums = check_checksums_file.read_text('utf-8')
        
        if checksums != check_checksums:
            print("Checksums file mismatch!")
            all_checks_passed = False
        else:
            print("Checksums file match.")

    for item in dataset_raw_dir.iterdir():
        if item.suffix not in [".json", ".csv"]:
            continue
        
        if '.meta.json' in item.name:
            check_against = check_dir / item.name
            
            if not check_against.exists():
                print(f"No {item.name} is found in {check_dir}. Copying as standard.")
                print("Next time this will be checked against. To reset the check, remove that file.")
                item.copy(check_against)
                all_checks_passed = False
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
        raise SystemExit(1)
    else:
        print("PASS: All checks passed.")


if __name__ == "__main__":
    main()

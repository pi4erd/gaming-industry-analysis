# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

import merge
import load
import integration_test
import check_raw

def main():
    load.main() # load datasets
    check_raw.main() # raw file checks (checksums etc)
    merge.main() # reconcile the datasets
    integration_test.main() # run integration test, whether data is reproducible


if __name__ == '__main__':
    main()

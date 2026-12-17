# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

import merge
import load
import integration_test
import check_raw
import classification
import visualize


def main():
    print("#### Loading step #################")
    load.main() # load datasets
    print("#### Check raw step ###############")
    check_raw.main() # raw file checks (checksums etc)
    print("#### Merge step ###################")
    merge.main() # reconcile the datasets
    print("#### Integrate step ###############")
    integration_test.main() # run integration test, whether data is reproducible
    
    print("#### Classification step ##########")
    classification.main() # classifies and creates yet another tables
    
    print("#### Visualization step ###########")
    visualize.main() # builds visualizations for a report


if __name__ == '__main__':
    main()

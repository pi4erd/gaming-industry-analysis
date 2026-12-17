# SPDX-FileCopyrightText: 2026 pi4erd
#
# SPDX-License-Identifier: AGPL-3.0-only

import sys

import merge
import load
import integration_test
import check_raw
import classification
import visualize


def main():
    skip_preparation = False
    only_visualize = False

    for i, arg in enumerate(sys.argv):
        if i == 0: continue # skip program name
        
        match arg:
            case '-s' | '--skip-preparation':
                skip_preparation = True
            case '-V' | '--only-visualize':
                only_visualize = True
            case _:
                raise ValueError(f"Invalid argument: {arg}")
    
    if only_visualize:
        print("#### Visualization step ###########")
        visualize.main() # builds visualizations for a report
        return
    
    if not skip_preparation:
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

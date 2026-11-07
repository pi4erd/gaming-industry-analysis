# Storage

A comparison was made between csv and json storage of a merged table.

| Storage format | Result | Notes |
| --- | --- |
| csv | 731 MiB | More efficient storage, but doesn't support objects for lists of genres. |
| json | 822 MiB | Less efficient, but allows for storage of arbitrary objects. |
| parquet | FAIL | Could not store without major modifications to data. |

My choise is json because storage waste is not high enough to justify additional
code to parse lists into data once again.

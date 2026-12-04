"""Clean, validate and split the raw bank marketing data.

Drops the duration column, runs the data validation checks (one for each of the 11
items on the checklist), and stops with an error if any check fails.

Reads: data/raw/bank-full.csv
Writes: data/processed/bank_train.csv, data/processed/bank_test.csv,
        results/tables/data_checks.csv
Owner: Abdul (see issue #68)
"""
"""Clean, validate and split the raw bank marketing data.

Runs one or more checks for each of the 11 items on the data validation
checklist, and stops with an error before writing anything if a check
fails. Then drops the duration column, removes the rows that become
duplicates without it, and splits the data into stratified training (80%)
and test (20%) sets.

Reads: the raw data file (given with --raw-data)
Writes: bank_train.csv and bank_test.csv to the --data-to folder,
        and data_checks.csv (Table 1) to the --table-to folder
Owner: Abdul (see issue #68)
"""

import os
import sys

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# let Python find the src/ folder in the root of the repository
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.find_correlated_pairs import find_correlated_pairs
from src.drop_columns_and_duplicates import drop_columns_and_duplicates

# the 17 columns we expect, in order (from bank-names.txt)
COLUMN_NAMES = [
    "age",
    "job",
    "marital",
    "education",
    "default",
    "balance",
    "housing",
    "loan",
    "contact",
    "day",
    "month",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "poutcome",
    "y",
]

# the target and its classes
TARGET = "y"
CLASSES = ["yes", "no"]

# allowed categories for each text column (from bank-names.txt)
CATEGORIES = {
    "job": [
        "admin.",
        "unknown",
        "unemployed",
        "management",
        "housemaid",
        "entrepreneur",
        "student",
        "blue-collar",
        "self-employed",
        "retired",
        "technician",
        "services",
    ],
    "marital": ["married", "divorced", "single"],
    "education": ["unknown", "secondary", "primary", "tertiary"],
    "default": ["yes", "no"],
    "housing": ["yes", "no"],
    "loan": ["yes", "no"],
    "contact": ["unknown", "telephone", "cellular"],
    "month": [
        "jan",
        "feb",
        "mar",
        "apr",
        "may",
        "jun",
        "jul",
        "aug",
        "sep",
        "oct",
        "nov",
        "dec",
    ],
    "poutcome": ["unknown", "other", "failure", "success"],
}

# lowest and highest believable value of each number we use
# The documentation gives no limits, so the maximums are set well above
# the values we saw in the training data, and only impossible ones fail
# (e.g., a typo like age 250). pdays is -1 when not contacted before.
VALUE_RANGES = {
    "age": (18, 100),
    "balance": (-20000, 200000),
    "campaign": (1, 100),
    "pdays": (-1, 1000),
    "previous": (0, 500),
}

# the data set is documented to have no missing values ("unknown" is a category)
MAX_MISSING = 0

# each class should make up at least this share of the rows
# (about 11.7% of clients subscribed, so this catches a bug that drops most of one class)
MIN_CLASS_SHARE = 0.05

# a feature this correlated with the target suggests a data leak
MAX_TARGET_CORRELATION = 0.9

# two features this correlated suggest a copied or duplicated column
MAX_FEATURE_CORRELATION = 0.9


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the raw data file (bank-full.csv).",
)
@click.option(
    "--data-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the train and test data in (created if it doesn't exist).",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the data checks table in (created if it doesn't exist).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split.",
)
def main(raw_data, data_to, table_to, seed):
    """Validate the raw data, and split it into training and test sets."""
    # check 1: correct file format (a semicolon-separated .csv file)
    if not raw_data.endswith(".csv"):
        raise click.ClickException(f"Expected a .csv file, but got {raw_data}.")
    try:
        # keep blank lines, so check 3 can find them
        bank = pd.read_csv(raw_data, sep=";", skip_blank_lines=False)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as e:
        raise click.ClickException(f"{raw_data} could not be read as a csv file: {e}")

    # check 2: correct column names, in the expected order
    if list(bank.columns) != COLUMN_NAMES:
        raise click.ClickException(
            f"Expected the columns {COLUMN_NAMES}, but found {list(bank.columns)}."
        )

    # check 3: no empty observations (a row where every value is missing)
    empty = bank.index[bank.isna().all(axis="columns")]
    if not empty.empty:
        raise click.ClickException(
            f"Empty rows found at these row numbers: {', '.join(str(i) for i in empty)}"
        )

    # check 4: missing values not beyond the threshold
    missing_check = pa.Check(
        lambda column: column.isna().mean() <= MAX_MISSING,
        # otherwise pandera drops the missing values before it counts them
        ignore_na=False,
        error=f"More than {MAX_MISSING:.0%} missing values.",
    )

    schema = pa.DataFrameSchema(
        {
            # check 5: correct data types. And check 7: no outlier or anomalous values
            **{
                column: pa.Column(
                    int, [missing_check, pa.Check.between(low, high)], nullable=True
                )
                for column, (low, high) in VALUE_RANGES.items()
            },
            # check 5: correct data types. And check 8: correct category levels
            **{
                column: pa.Column(
                    str, [missing_check, pa.Check.isin(levels)], nullable=True
                )
                for column, levels in CATEGORIES.items()
            },
            # the target: correct type and classes
            TARGET: pa.Column(
                str, [missing_check, pa.Check.isin(CLASSES)], nullable=True
            ),
            # not used in the analysis: we only check the name and the type
            "day": pa.Column(int),
            "duration": pa.Column(int),
        },
        # check 6: no duplicate observations (two identical rows)
        unique=COLUMN_NAMES,
        # check 2 again: no columns missing or extra
        strict=True,
    )

    # lazy=True: run every check and report all failures, not only the first
    try:
        schema.validate(bank, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check", "failure_case", "index"]]
        raise click.ClickException(
            f"The raw data failed validation:\n{failures.to_string(index=False)}"
        )

    # Table 1 for the report: basic facts about the full raw data
    # (all checks above passed, so these confirm the file was read correctly)
    data_checks = pd.DataFrame(
        {
            "Check": [
                "Number of rows",
                "Number of columns",
                "Empty cells",
                "Duplicate rows (raw data)",
            ],
            "Result": [
                bank.shape[0],
                bank.shape[1],
                bank.isna().sum().sum(),
                bank.duplicated().sum(),
            ],
        }
    )

    # clean: drop duration, which is only known after the call ends,
    # so it can't be used to predict before calling a client. Some rows
    # differ only in duration, so they become identical once it is dropped:
    # remove these duplicates, so the same row can't end up in both the
    # training and the test set.
    bank, duplicates_removed = drop_columns_and_duplicates(bank, ["duration"])
    data_checks.loc[len(data_checks)] = [
        "Duplicate rows after dropping duration (removed)",
        duplicates_removed,
    ]

    # check 9: the target follows the expected distribution
    class_shares = (
        bank[TARGET].value_counts(normalize=True).reindex(CLASSES, fill_value=0)
    )
    if class_shares.min() < MIN_CLASS_SHARE:
        raise click.ClickException(
            f"A class has less than {MIN_CLASS_SHARE:.0%} of the rows:\n{class_shares.to_string()}"
        )

    # split into training (80%) and test (20%) sets, keeping the same
    # share of subscribers in both (stratified)
    bank_train, bank_test = train_test_split(
        bank,
        test_size=0.20,
        stratify=bank[TARGET],
        random_state=seed,
    )

    # the correlation checks use the training data only,
    # so we don't learn anything from the test data.
    numeric_features = list(VALUE_RANGES)
    is_yes = (bank_train[TARGET] == "yes").astype(int)

    # check 10: no anomalous correlations between the target and the features
    target_corr = bank_train[numeric_features].corrwith(is_yes).abs()
    anomalous = target_corr[target_corr > MAX_TARGET_CORRELATION]
    if not anomalous.empty:
        raise click.ClickException(
            f"Anomalous correlations between the target and these features:\n{anomalous.to_string()}"
        )

    # check 11: no anomalous correlations between features
    pairs = find_correlated_pairs(bank_train[numeric_features], MAX_FEATURE_CORRELATION)
    if not pairs.empty:
        raise click.ClickException(
            "Anomalous correlations between these features:\n"
            + pairs.to_string(index=False)
        )

    os.makedirs(data_to, exist_ok=True)
    bank_train.to_csv(os.path.join(data_to, "bank_train.csv"), index=False)
    bank_test.to_csv(os.path.join(data_to, "bank_test.csv"), index=False)

    os.makedirs(table_to, exist_ok=True)
    data_checks.to_csv(os.path.join(table_to, "data_checks.csv"), index=False)


if __name__ == "__main__":
    main()

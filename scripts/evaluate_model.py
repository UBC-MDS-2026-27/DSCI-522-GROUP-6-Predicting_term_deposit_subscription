"""Evaluate the final Logistic Regression model on the test set.

Loads the fitted Logistic Regression pipeline, predicts on the test
data, and saves the evaluation metrics (Table 11) and the confusion
matrix (Table 12).

Reads: test CSV given with --test-data (comma-separated,
       typically data/processed/bank_test.csv)
       fitted model given with --model-from
       (typically results/models/bank_logreg.pickle)
Writes: test_scores.csv and confusion_matrix.csv to --table-to
        (typically results/tables/)
Owner: David (see issue #67)
"""

import os
import pickle
import sys

import click
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

# Add the project root to the Python path to import functions from src/.
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

# The saved pipeline uses transform_pdays inside a FunctionTransformer.
# It is not called directly here; pickle needs src.transform_pdays.transform_pdays
# to remain importable when the fitted pipeline is loaded.
from src.transform_pdays import transform_pdays


@click.command()
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the test CSV file.",
)
@click.option(
    "--model-from",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the fitted model pickle file.",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the test scores and confusion matrix in (created if it doesn't exist).",
)
def main(test_data, model_from, table_to):
    """Evaluate the saved model and write the test scores and confusion matrix."""

    bank_test = pd.read_csv(test_data)

    X_test = bank_test.drop(columns="y")
    y_test = bank_test["y"]

    with open(model_from, "rb") as f:
        reg_pipe = pickle.load(f)

    y_pred = reg_pipe.predict(X_test)

    test_results = pd.DataFrame(
        {
            "Metric": ["Accuracy", "Precision", "Recall", "F1"],
            "Test": [
                accuracy_score(y_test, y_pred),
                precision_score(y_test, y_pred, pos_label="yes", zero_division=0),
                recall_score(y_test, y_pred, pos_label="yes", zero_division=0),
                f1_score(y_test, y_pred, pos_label="yes", zero_division=0),
            ],
        }
    )

    os.makedirs(table_to, exist_ok=True)

    test_results.set_index("Metric").round(3).to_csv(
        os.path.join(table_to, "test_scores.csv")
    )

    # Confusion matrix (Table 12): rows are the actual outcomes and
    # columns are the predictions, in the same order ("no", then "yes").
    counts = confusion_matrix(y_test, y_pred, labels=["no", "yes"])
    confusion = pd.DataFrame(
        counts,
        index=pd.Index(["Did not subscribe", "Subscribed"], name="Actual outcome"),
        columns=["Predicted: did not subscribe", "Predicted: subscribed"],
    )
    confusion.to_csv(os.path.join(table_to, "confusion_matrix.csv"))


if __name__ == "__main__":
    main()

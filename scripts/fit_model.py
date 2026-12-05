"""Compare models with cross-validation and fit the final model.

Runs 5-fold cross-validation for a Dummy Classifier, Logistic Regression and
K-Nearest Neighbours, saves the results (Tables 7-10), and fits the final
Logistic Regression model on all the training data.

Reads: training CSV given with --training-data (comma-separated,
       typically data/processed/bank_train.csv)
Writes: bank_logreg.pickle to --model-to (typically results/models/)
        cv_dummy.csv, cv_logreg.csv, cv_knn.csv, and
        cv_comparison.csv to --table-to (typically results/tables/)
Options: --seed sets the random seed for cross-validation and
         Logistic Regression (default: 123).
Owner: David (see issue #67)
"""

import os
import pickle

import click
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    f1_score,
    make_scorer,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (
    FunctionTransformer,
    OneHotEncoder,
    OrdinalEncoder,
    StandardScaler,
)

from preprocessing import transform_pdays


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training CSV file.",
)
@click.option(
    "--model-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the fitted model in (created if it doesn't exist).",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save cross-validation tables in (created if it doesn't exist).",
)
@click.option(
    "--seed",
    type=int,
    default=123,
    show_default=True,
    help="Random seed for cross-validation and Logistic Regression.",
)
def main(training_data, model_to, table_to, seed):
    """Compare three classifiers and save the final fitted model."""
    bank_train = pd.read_csv(training_data)

    os.makedirs(model_to, exist_ok=True)
    os.makedirs(table_to, exist_ok=True)

    X_train = bank_train.drop(columns="y")
    y_train = bank_train["y"]

    numeric_features = ["age", "balance", "campaign", "previous"]

    categorical_features = [
        "job",
        "marital",
        "education",
        "contact",
        "month",
        "poutcome",
    ]

    binary_features = ["default", "housing", "loan"]
    contacted_features = ["previously_contacted"]

    numeric_pipe = make_pipeline(StandardScaler())

    categorical_pipe = make_pipeline(OneHotEncoder(handle_unknown="ignore"))

    binary_pipe = make_pipeline(
        OrdinalEncoder(categories=[["no", "yes"]] * len(binary_features))
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipe, numeric_features),
            ("categorical", categorical_pipe, categorical_features),
            ("binary", binary_pipe, binary_features),
            ("contacted", "passthrough", contacted_features),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )

    full_preprocessor = make_pipeline(
        FunctionTransformer(transform_pdays, validate=False),
        preprocessor,
    )

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=seed,
    )

    scoring = {
        "accuracy": "accuracy",
        "precision": make_scorer(precision_score, pos_label="yes", zero_division=0),
        "recall": make_scorer(recall_score, pos_label="yes", zero_division=0),
        "f1": make_scorer(f1_score, pos_label="yes", zero_division=0),
    }

    # Dummy Classifier (Table 7)
    dummy_pipe = make_pipeline(
        full_preprocessor,
        DummyClassifier(strategy="most_frequent"),
    )

    dummy_scores = cross_validate(
        dummy_pipe,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
    )

    dummy_results = pd.DataFrame(
        {
            "Metric": ["Accuracy", "Precision", "Recall", "F1"],
            "Train": [
                dummy_scores["train_accuracy"].mean(),
                dummy_scores["train_precision"].mean(),
                dummy_scores["train_recall"].mean(),
                dummy_scores["train_f1"].mean(),
            ],
            "Validation": [
                dummy_scores["test_accuracy"].mean(),
                dummy_scores["test_precision"].mean(),
                dummy_scores["test_recall"].mean(),
                dummy_scores["test_f1"].mean(),
            ],
        }
    )

    dummy_results.set_index("Metric").round(3).to_csv(
        os.path.join(table_to, "cv_dummy.csv")
    )

    # Logistic Regression (Table 8)
    reg_pipe = make_pipeline(
        full_preprocessor,
        LogisticRegression(max_iter=2000, random_state=seed),
    )

    reg_scores = cross_validate(
        reg_pipe,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
    )

    reg_results = pd.DataFrame(
        {
            "Metric": ["Accuracy", "Precision", "Recall", "F1"],
            "Train": [
                reg_scores["train_accuracy"].mean(),
                reg_scores["train_precision"].mean(),
                reg_scores["train_recall"].mean(),
                reg_scores["train_f1"].mean(),
            ],
            "Validation": [
                reg_scores["test_accuracy"].mean(),
                reg_scores["test_precision"].mean(),
                reg_scores["test_recall"].mean(),
                reg_scores["test_f1"].mean(),
            ],
        }
    )

    reg_results.set_index("Metric").round(3).to_csv(
        os.path.join(table_to, "cv_logreg.csv")
    )

    # K-Nearest Neighbours (Table 9)
    knn_pipe = make_pipeline(
        full_preprocessor,
        KNeighborsClassifier(n_neighbors=5),
    )

    knn_scores = cross_validate(
        knn_pipe,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
    )

    knn_results = pd.DataFrame(
        {
            "Metric": ["Accuracy", "Precision", "Recall", "F1"],
            "Train": [
                knn_scores["train_accuracy"].mean(),
                knn_scores["train_precision"].mean(),
                knn_scores["train_recall"].mean(),
                knn_scores["train_f1"].mean(),
            ],
            "Validation": [
                knn_scores["test_accuracy"].mean(),
                knn_scores["test_precision"].mean(),
                knn_scores["test_recall"].mean(),
                knn_scores["test_f1"].mean(),
            ],
        }
    )

    knn_results.set_index("Metric").round(3).to_csv(
        os.path.join(table_to, "cv_knn.csv")
    )

    # Validation scores summary
    comparison_df = pd.concat(
        [
            dummy_results.assign(Model="Dummy"),
            reg_results.assign(Model="Logistic Regression"),
            knn_results.assign(Model="KNN"),
        ],
        ignore_index=True,
    )

    comparison_df.pivot(
        index="Model",
        columns="Metric",
        values="Validation",
    )[
        ["Accuracy", "Precision", "Recall", "F1"]
    ].round(3).to_csv(os.path.join(table_to, "cv_comparison.csv"))

    # Fit the final model on the whole training set
    reg_pipe.fit(X_train, y_train)

    with open(os.path.join(model_to, "bank_logreg.pickle"), "wb") as f:
        pickle.dump(reg_pipe, f)


if __name__ == "__main__":
    main()

"""Tests for cross_validate_model(), including normal, edge, and error cases."""

import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier
from sklearn.metrics import f1_score, make_scorer, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_validate

from src.cross_validate_model import cross_validate_model


@pytest.fixture
def bank_like():
    # Small balanced dataset resembling the project's binary classification task.
    # Each class has enough observations for 2-fold stratified cross-validation.
    X = pd.DataFrame(
        {
            "age": [20, 30, 40, 50, 60, 70, 25, 35],
            "balance": [100, 200, 300, 400, 500, 600, 150, 250],
        }
    )
    y = pd.Series(["no", "yes", "no", "yes", "no", "yes", "no", "yes"])
    return X, y


@pytest.fixture
def cv():
    return StratifiedKFold(n_splits=2, shuffle=True, random_state=123)


@pytest.fixture
def scoring():
    # Match the positive-class scoring used in scripts/fit_model.py.
    return {
        "accuracy": "accuracy",
        "precision": make_scorer(precision_score, pos_label="yes", zero_division=0),
        "recall": make_scorer(recall_score, pos_label="yes", zero_division=0),
        "f1": make_scorer(f1_score, pos_label="yes", zero_division=0),
    }


# Normal cases


def test_returns_data_frame(bank_like, cv, scoring):
    X, y = bank_like
    result = cross_validate_model(
        DummyClassifier(strategy="most_frequent"), X, y, cv, scoring
    )
    assert isinstance(result, pd.DataFrame)


def test_columns_and_metric_order(bank_like, cv, scoring):
    X, y = bank_like
    result = cross_validate_model(
        DummyClassifier(strategy="most_frequent"), X, y, cv, scoring
    )

    assert list(result.columns) == [
        "Metric",
        "Train",
        "Train Std",
        "Validation",
        "Validation Std",
    ]
    assert result["Metric"].tolist() == [
        "Accuracy",
        "Precision",
        "Recall",
        "F1",
    ]


def test_matches_sklearn_cross_validation_means_and_stds(bank_like, cv, scoring):
    X, y = bank_like
    model = DummyClassifier(strategy="most_frequent")

    result = cross_validate_model(model, X, y, cv, scoring)
    raw_scores = cross_validate(
        model, X, y, cv=cv, scoring=scoring, return_train_score=True
    )

    # Check the mean and standard deviation across CV folds.
    # NumPy's default ddof=0 is used for standard deviation.
    for metric in ["accuracy", "precision", "recall", "f1"]:
        row = result.loc[result["Metric"] == metric.capitalize()].iloc[0]

        assert row["Train"] == pytest.approx(raw_scores[f"train_{metric}"].mean())
        assert row["Train Std"] == pytest.approx(
            raw_scores[f"train_{metric}"].std(ddof=0)
        )
        assert row["Validation"] == pytest.approx(raw_scores[f"test_{metric}"].mean())
        assert row["Validation Std"] == pytest.approx(
            raw_scores[f"test_{metric}"].std(ddof=0)
        )


def test_expected_dummy_accuracy(bank_like, cv, scoring):
    X, y = bank_like
    result = cross_validate_model(
        DummyClassifier(strategy="most_frequent"), X, y, cv, scoring
    )

    accuracy = result.loc[result["Metric"] == "Accuracy", "Validation"].iloc[0]

    # Each validation fold is balanced, so always predicting one class
    # produces an accuracy of 0.5.
    assert accuracy == pytest.approx(0.5)


def test_does_not_modify_input_data(bank_like, cv, scoring):
    X, y = bank_like
    original_X = X.copy(deep=True)
    original_y = y.copy(deep=True)

    cross_validate_model(DummyClassifier(strategy="most_frequent"), X, y, cv, scoring)

    pd.testing.assert_frame_equal(X, original_X)
    pd.testing.assert_series_equal(y, original_y)


# Edge cases


def test_two_fold_cross_validation(bank_like, cv, scoring):
    X, y = bank_like
    result = cross_validate_model(
        DummyClassifier(strategy="most_frequent"), X, y, cv, scoring
    )

    # Two folds are the minimum valid number for cross-validation.
    assert len(result) == 4
    assert result["Validation"].notna().all()


def test_all_negative_predictions_have_zero_positive_scores(bank_like, cv, scoring):
    X, y = bank_like
    result = cross_validate_model(
        DummyClassifier(strategy="constant", constant="no"),
        X,
        y,
        cv,
        scoring,
    )

    # A model predicting only "no" has zero precision, recall, and F1
    # for the positive class "yes".
    positive_metrics = result[result["Metric"].isin(["Precision", "Recall", "F1"])]

    assert (positive_metrics["Validation"] == 0).all()


def test_perfect_predictions(bank_like, cv, scoring):
    X, y = bank_like

    # Predict the label using a feature that perfectly separates classes.
    X = X.copy()
    X["signal"] = [0, 1, 0, 1, 0, 1, 0, 1]

    from sklearn.tree import DecisionTreeClassifier

    result = cross_validate_model(
        DecisionTreeClassifier(random_state=123),
        X[["signal"]],
        y,
        cv,
        scoring,
    )

    assert np.allclose(result["Validation"], 1.0)


def test_single_feature_input(bank_like, cv, scoring):
    X, y = bank_like
    result = cross_validate_model(
        DummyClassifier(strategy="most_frequent"),
        X[["age"]],
        y,
        cv,
        scoring,
    )

    assert len(result) == 4


# Errors


def test_invalid_model_raises_error(bank_like, cv, scoring):
    X, y = bank_like

    with pytest.raises(
        TypeError,
        match="model must be a scikit-learn-compatible estimator with a fit method",
    ):
        cross_validate_model("not_a_model", X, y, cv, scoring)


@pytest.mark.parametrize("invalid_cv", [0, 1, -1])
def test_invalid_cv_raises_error(bank_like, scoring, invalid_cv):
    X, y = bank_like
    with pytest.raises(ValueError):
        cross_validate_model(DummyClassifier(), X, y, invalid_cv, scoring)


def test_missing_required_scoring_metric_raises_error(bank_like, cv):
    X, y = bank_like

    incomplete_scoring = {"accuracy": "accuracy"}

    # Missing required metrics should produce a clear error message.
    with pytest.raises(
        ValueError,
        match="scoring is missing required metrics: precision, recall, f1",
    ):
        cross_validate_model(DummyClassifier(), X, y, cv, incomplete_scoring)

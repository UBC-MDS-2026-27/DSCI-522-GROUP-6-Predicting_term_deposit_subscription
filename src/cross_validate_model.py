# Refactored from the repeated cross-validation and results-table code
# in scripts/fit_model.py for DSCI 522 Milestone 4.
"""Utilities for summarizing classification cross-validation results."""

import pandas as pd
from sklearn.model_selection import cross_validate


def cross_validate_model(model, X, y, cv, scoring):
    """Run cross-validation and summarize mean and std of train and validation scores.

    Parameters
    ----------
    model : sklearn-compatible estimator
        Model or pipeline to evaluate.
    X : array-like
        Input features.
    y : array-like
        Target labels.
    cv : cross-validation splitter
        Cross-validation strategy.
    scoring : dict
        Scoring metrics. Must contain accuracy, precision, recall, and f1.

    Returns
    -------
    pandas.DataFrame
        Mean and standard deviation of training and validation scores
        for each metric. Standard deviations are calculated across CV
        folds using ddof=0.

    Raises
    ------
    TypeError
        If model does not implement the fit method.
    ValueError
        If scoring is not a dictionary or is missing required metrics.

    Examples
    --------
    >>> from sklearn.dummy import DummyClassifier
    >>> from sklearn.model_selection import StratifiedKFold
    >>> model = DummyClassifier(strategy="most_frequent")
    >>> X = [[0], [1], [0], [1]]
    >>> y = ["no", "yes", "no", "yes"]
    >>> cv = StratifiedKFold(n_splits=2)
    >>> scoring = {
    ...     "accuracy": "accuracy",
    ...     "precision": "precision",
    ...     "recall": "recall",
    ...     "f1": "f1",
    ... }
    >>> results = cross_validate_model(model, X, y, cv, scoring)
    >>> list(results.columns)
    ['Metric', 'Train', 'Train Std', 'Validation', 'Validation Std']
    """
    required_metrics = ["accuracy", "precision", "recall", "f1"]

    if not hasattr(model, "fit") or not callable(model.fit):
        raise TypeError(
            "model must be a scikit-learn-compatible estimator with a fit method"
        )

    if not isinstance(scoring, dict):
        raise ValueError(
            "scoring must be a dictionary containing: accuracy, precision, recall, f1"
        )

    missing_metrics = [metric for metric in required_metrics if metric not in scoring]

    if missing_metrics:
        raise ValueError(
            f"scoring is missing required metrics: {', '.join(missing_metrics)}"
        )

    scores = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
    )

    metrics = required_metrics

    return pd.DataFrame(
        {
            "Metric": [metric.capitalize() for metric in metrics],
            "Train": [scores[f"train_{metric}"].mean() for metric in metrics],
            "Train Std": [scores[f"train_{metric}"].std() for metric in metrics],
            "Validation": [scores[f"test_{metric}"].mean() for metric in metrics],
            "Validation Std": [scores[f"test_{metric}"].std() for metric in metrics],
        }
    )

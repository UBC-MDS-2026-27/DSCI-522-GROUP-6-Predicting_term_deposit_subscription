# Refactored from the repeated cross-validation and results-table code
# in scripts/fit_model.py for DSCI 522 Milestone 4.
"""Utilities for summarizing classification cross-validation results."""

import pandas as pd
from sklearn.model_selection import cross_validate


def cross_validate_model(model, X, y, cv, scoring):
    """Run cross-validation and summarize mean train and validation scores.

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
        Mean training and validation scores for each metric.
    """
    scores = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
    )

    metrics = ["accuracy", "precision", "recall", "f1"]

    return pd.DataFrame(
        {
            "Metric": [metric.capitalize() for metric in metrics],
            "Train": [
                scores[f"train_{metric}"].mean() for metric in metrics
            ],
            "Validation": [
                scores[f"test_{metric}"].mean() for metric in metrics
            ],
        }
    )

# Based on the idea of find_correlated_pairs() in the DSCI 522 example
# project "Breast Cancer Predictor" (release 3.0.0, MIT License):
# https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor
import numpy as np
import pandas as pd


def find_correlated_pairs(data, threshold):
    """Find the pairs of columns whose absolute correlation is above a threshold.

    The Pearson correlation is used, in absolute value, so a strong negative
    correlation is reported too. Each pair is listed once, in the order the
    columns appear in `data`.

    Parameters
    ----------
    data : pandas.DataFrame
        The data, with only numeric columns.
    threshold : float
        Report the pairs whose absolute correlation is above this value.
        It must be between 0 and 1.

    Returns
    -------
    pandas.DataFrame
        One row per pair, with the columns "first", "second" and
        "correlation", sorted from the highest correlation to the lowest.
        It has no rows if no pair is above the threshold.

    Raises
    ------
    TypeError
        If `data` is not a pandas DataFrame, or has a non-numeric column.
    ValueError
        If `threshold` is not between 0 and 1.

    Examples
    --------
    >>> data = pd.DataFrame({"age": [20, 30, 40], "balance": [200, 310, 390]})
    >>> find_correlated_pairs(data, 0.9)
      first   second  correlation
    0   age  balance     0.995871
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")
    non_numeric = data.select_dtypes(exclude="number").columns
    if len(non_numeric) > 0:
        raise TypeError(f"These columns are not numeric: {', '.join(non_numeric)}")
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1.")

    correlations = data.corr().abs()
    # keep only the cells above the diagonal, so each pair appears once
    # (the diagonal is each column with itself)
    above_diagonal = np.triu(np.ones(correlations.shape, dtype=bool), k=1)
    pairs = (
        correlations.where(above_diagonal)
        .stack()
        .rename_axis(["first", "second"])
        .reset_index(name="correlation")
    )
    return (
        pairs[pairs["correlation"] > threshold]
        .sort_values("correlation", ascending=False)
        .reset_index(drop=True)
    )

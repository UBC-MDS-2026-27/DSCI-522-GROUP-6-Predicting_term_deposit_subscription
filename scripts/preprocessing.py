"""Shared preprocessing for the model scripts.

Contains transform_pdays, which turns pdays into a binary previously_contacted
feature. It is imported by fit_model.py and evaluate_model.py (not run on its
own), so the saved model can be loaded in a different script.

Owner: David (see issue #67)
"""

"""Preprocessing helper for the Bank Marketing data set.
Transforms the pdays feature into a binary previously_contacted feature.
Used by: fit_model.py and evaluate_model.py
"""


def transform_pdays(X):
    """Transform pdays into a binary previously_contacted feature.

    Input feature data containing the pdays column.

    A copy of the input data with pdays replaced by
    previously_contacted, where 0 indicates no previous contact
    and 1 indicates previous contact.
    """
    X = X.copy()
    X["previously_contacted"] = (X["pdays"] != -1).astype(int)
    return X.drop(columns=["pdays"])

import pandas as pd


def summarize_subscription_rates(data, columns, target="y", positive="yes"):
    """Calculate the subscription rate and the number of clients for each level.

    For every column in `columns`, the clients are grouped by the levels of
    that column. For each level, the function returns the share of clients
    whose `target` equals `positive` (the subscription rate) and the number
    of clients in the level (the sample size).

    Parameters
    ----------
    data : pandas.DataFrame
        The data, with one row per client.
    columns : list of str
        The names of the columns to summarize. Each one must be a column of
        `data`.
    target : str, default "y"
        The name of the target column.
    positive : str, default "yes"
        The value of `target` that counts as a subscription.

    Returns
    -------
    pandas.DataFrame
        One row per feature level, with the columns "feature" (the column
        name), "category" (the level, as text), "rate" (between 0 and 1) and
        "n" (the number of clients). The rows are in the order of `columns`,
        and the levels of each column are sorted. It is empty if `columns` is
        empty.

    Raises
    ------
    TypeError
        If `data` is not a pandas DataFrame.
    ValueError
        If `target` or a name in `columns` is not a column of `data`.

    Examples
    --------
    >>> data = pd.DataFrame(
    ...     {"housing": ["yes", "yes", "no", "no"], "y": ["no", "yes", "yes", "yes"]}
    ... )
    >>> summarize_subscription_rates(data, ["housing"])
       feature category  rate  n
    0  housing       no   1.0  2
    1  housing      yes   0.5  2
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")
    missing = [name for name in [target, *columns] if name not in data.columns]
    if missing:
        raise ValueError(f"These columns are not in data: {', '.join(missing)}")

    subscribed = data[target] == positive
    pieces = []
    for column in columns:
        grouped = subscribed.groupby(data[column])
        piece = pd.DataFrame(
            {
                "feature": column,
                "category": grouped.mean().index.astype(str),
                "rate": grouped.mean().to_numpy(),
                "n": grouped.size().to_numpy(),
            }
        )
        pieces.append(piece)

    if not pieces:
        return pd.DataFrame(columns=["feature", "category", "rate", "n"])
    return pd.concat(pieces, ignore_index=True)

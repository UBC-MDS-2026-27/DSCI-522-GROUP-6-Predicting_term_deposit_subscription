import pandas as pd


def drop_columns_and_duplicates(data, columns):
    """Drop columns, then remove the duplicate rows that this creates.

    Rows that differ only in a dropped column become identical once it is
    removed. Keeping them could put the same row in both the training and
    the test set, so only the first copy of each duplicate row is kept.

    Parameters
    ----------
    data : pandas.DataFrame
        The data.
    columns : list of str
        The names of the columns to drop. Each one must be a column of `data`.

    Returns
    -------
    tuple of (pandas.DataFrame, int)
        The data without `columns` and without duplicate rows (the first copy
        of each is kept, with its original row index), and the number of
        duplicate rows that were removed.

    Raises
    ------
    TypeError
        If `data` is not a pandas DataFrame.
    ValueError
        If a name in `columns` is not a column of `data`.

    Examples
    --------
    >>> data = pd.DataFrame({"age": [30, 30, 40], "duration": [100, 250, 90]})
    >>> cleaned, removed = drop_columns_and_duplicates(data, ["duration"])
    >>> cleaned
       age
    0   30
    2   40
    >>> removed
    1
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")
    missing = [column for column in columns if column not in data.columns]
    if missing:
        raise ValueError(f"These columns are not in data: {', '.join(missing)}")

    dropped = data.drop(columns=columns)
    is_duplicate = dropped.duplicated()
    return dropped[~is_duplicate], int(is_duplicate.sum())

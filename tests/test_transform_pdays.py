"""Unit tests for the transform_pdays preprocessing function."""

import pandas as pd
import pandas.testing as pdt
import pytest

from src.transform_pdays import transform_pdays

# Normal tests


def test_transform_pdays_converts_contact_history():
    """Convert -1 to 0 and all other pdays values to 1."""
    X = pd.DataFrame(
        {
            "pdays": [-1, 0, 5, 30],
            "age": [25, 35, 45, 55],
        }
    )

    result = transform_pdays(X)

    assert "pdays" not in result.columns
    assert result["previously_contacted"].tolist() == [0, 1, 1, 1]
    assert result["age"].tolist() == [25, 35, 45, 55]


def test_transform_pdays_all_never_contacted():
    """Convert a column containing only -1 values to zeros."""
    X = pd.DataFrame({"pdays": [-1, -1, -1]})

    result = transform_pdays(X)

    assert result["previously_contacted"].tolist() == [0, 0, 0]


def test_transform_pdays_all_previously_contacted():
    """Convert non-negative pdays values to ones."""
    X = pd.DataFrame({"pdays": [0, 1, 15, 100]})

    result = transform_pdays(X)

    assert result["previously_contacted"].tolist() == [1, 1, 1, 1]


def test_transform_pdays_preserves_other_columns():
    """Preserve numeric and categorical features."""
    X = pd.DataFrame(
        {
            "pdays": [-1, 10],
            "age": [25, 40],
            "job": ["student", "management"],
            "balance": [100, 2000],
        }
    )

    result = transform_pdays(X)

    assert result["age"].tolist() == [25, 40]
    assert result["job"].tolist() == ["student", "management"]
    assert result["balance"].tolist() == [100, 2000]
    assert "pdays" not in result.columns


# Edge tests


def test_transform_pdays_does_not_modify_input():
    """Leave the original DataFrame unchanged."""
    X = pd.DataFrame(
        {
            "pdays": [-1, 10],
            "balance": [100, 200],
        }
    )
    original = X.copy(deep=True)

    transform_pdays(X)

    pdt.assert_frame_equal(X, original)


def test_transform_pdays_preserves_index():
    """Preserve custom row indexes."""
    X = pd.DataFrame(
        {"pdays": [-1, 12]},
        index=["client_a", "client_b"],
    )

    result = transform_pdays(X)

    assert result.index.tolist() == ["client_a", "client_b"]


def test_transform_pdays_empty_dataframe():
    """Handle an empty DataFrame containing the pdays column."""
    X = pd.DataFrame({"pdays": pd.Series(dtype="int64")})

    result = transform_pdays(X)

    assert result.empty
    assert "pdays" not in result.columns
    assert "previously_contacted" in result.columns


def test_transform_pdays_single_row():
    """Handle a DataFrame containing only one row."""
    X = pd.DataFrame({"pdays": [-1], "age": [30]})

    result = transform_pdays(X)

    assert len(result) == 1
    assert result["previously_contacted"].iloc[0] == 0
    assert result["age"].iloc[0] == 30


def test_transform_pdays_preserves_row_order():
    """Preserve row order during transformation."""
    X = pd.DataFrame(
        {
            "client_id": [103, 101, 102],
            "pdays": [5, -1, 20],
        }
    )

    result = transform_pdays(X)

    assert result["client_id"].tolist() == [103, 101, 102]
    assert result["previously_contacted"].tolist() == [1, 0, 1]


def test_transform_pdays_nan_values():
    """Document the current behavior for missing pdays values."""
    X = pd.DataFrame({"pdays": [-1, float("nan"), 5]})

    result = transform_pdays(X)

    # Under the current implementation, NaN != -1 evaluates to True.
    assert result["previously_contacted"].tolist() == [0, 1, 1]


# Error tests


def test_transform_pdays_missing_pdays_column():
    """Raise KeyError when the required pdays column is missing."""
    X = pd.DataFrame({"age": [25, 35]})

    with pytest.raises(KeyError, match="pdays"):
        transform_pdays(X)


def test_transform_pdays_invalid_input_type():
    """Raise an error when the input is not a DataFrame."""
    X = [1, 2, 3]

    with pytest.raises((AttributeError, TypeError)):
        transform_pdays(X)

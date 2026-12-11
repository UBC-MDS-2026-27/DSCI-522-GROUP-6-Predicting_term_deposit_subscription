# Adapted from tests/test_find_correlated_pairs.py in the DSCI 522 example
# project "Breast Cancer Predictor" (release 3.0.0, MIT License):
# https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor
import pandas as pd
import pytest

from src.find_correlated_pairs import find_correlated_pairs


@pytest.fixture
def bank_like():
    # balance rises with age, campaign falls as age rises,
    # and previous is unrelated to the others
    return pd.DataFrame(
        {
            "age": [20, 30, 40, 50, 60],
            "balance": [200, 300, 400, 500, 600],
            "campaign": [5, 4, 3, 2, 1.5],
            "previous": [1, 0, 1, 0, 1],
        }
    )


# Normal cases


def test_finds_positive_and_negative_correlations(bank_like):
    pairs = find_correlated_pairs(bank_like, 0.9)
    found = set(zip(pairs["first"], pairs["second"]))
    assert found == {("age", "balance"), ("age", "campaign"), ("balance", "campaign")}


def test_columns_and_order(bank_like):
    pairs = find_correlated_pairs(bank_like, 0.9)
    assert list(pairs.columns) == ["first", "second", "correlation"]
    # highest correlation first: age and balance are perfectly correlated
    assert pairs.loc[0, ["first", "second"]].tolist() == ["age", "balance"]
    assert pairs["correlation"].is_monotonic_decreasing


def test_correlations_are_absolute_values(bank_like):
    pairs = find_correlated_pairs(bank_like, 0.9)
    assert (pairs["correlation"] > 0).all()


def test_does_not_change_the_data(bank_like):
    before = bank_like.copy()
    find_correlated_pairs(bank_like, 0.9)
    pd.testing.assert_frame_equal(bank_like, before)


# Edge cases


def test_no_pair_above_threshold_returns_empty_data_frame(bank_like):
    pairs = find_correlated_pairs(bank_like[["age", "previous"]], 0.9)
    assert pairs.empty
    assert list(pairs.columns) == ["first", "second", "correlation"]


def test_one_column_has_no_pairs(bank_like):
    assert find_correlated_pairs(bank_like[["age"]], 0.5).empty


# Errors


def test_not_a_data_frame_raises_error():
    with pytest.raises(TypeError, match="DataFrame"):
        find_correlated_pairs([[1, 2], [3, 4]], 0.9)


def test_non_numeric_column_raises_error(bank_like):
    bank_like["y"] = ["yes", "no", "no", "yes", "no"]
    with pytest.raises(TypeError, match="y"):
        find_correlated_pairs(bank_like, 0.9)


@pytest.mark.parametrize("threshold", [-0.1, 1.5, float("nan")])
def test_threshold_out_of_range_raises_error(bank_like, threshold):
    with pytest.raises(ValueError, match="between 0 and 1"):
        find_correlated_pairs(bank_like, threshold)

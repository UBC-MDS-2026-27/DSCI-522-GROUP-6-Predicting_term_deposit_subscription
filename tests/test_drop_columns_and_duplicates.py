import pandas as pd
import pytest

from src.drop_columns_and_duplicates import drop_columns_and_duplicates


@pytest.fixture
def clients():
    # rows 0 and 1 differ only in duration, so they become duplicates
    # once duration is dropped; rows 2 and 3 differ in job too
    return pd.DataFrame(
        {
            "age": [30, 30, 40, 40, 50],
            "job": ["admin.", "admin.", "services", "retired", "student"],
            "duration": [100, 250, 90, 90, 60],
        }
    )


# Normal cases


def test_removes_rows_that_become_duplicates(clients):
    cleaned, removed = drop_columns_and_duplicates(clients, ["duration"])
    assert removed == 1
    # the first copy is kept, with its original index
    assert cleaned.index.tolist() == [0, 2, 3, 4]


def test_drops_the_columns_and_keeps_the_others(clients):
    cleaned, _ = drop_columns_and_duplicates(clients, ["duration"])
    assert list(cleaned.columns) == ["age", "job"]


def test_drops_several_columns(clients):
    # without job and duration, rows 0-1 and 2-3 become duplicates
    cleaned, removed = drop_columns_and_duplicates(clients, ["duration", "job"])
    assert removed == 2
    assert cleaned["age"].tolist() == [30, 40, 50]


def test_does_not_change_the_data(clients):
    before = clients.copy()
    drop_columns_and_duplicates(clients, ["duration"])
    pd.testing.assert_frame_equal(clients, before)


# Edge cases


def test_no_duplicates_removes_nothing(clients):
    cleaned, removed = drop_columns_and_duplicates(clients, ["age"])
    assert removed == 0
    assert len(cleaned) == len(clients)


def test_no_columns_to_drop(clients):
    cleaned, removed = drop_columns_and_duplicates(clients, [])
    assert removed == 0
    pd.testing.assert_frame_equal(cleaned, clients)


def test_all_rows_become_one(clients):
    same = clients.assign(age=30, job="admin.")
    cleaned, removed = drop_columns_and_duplicates(same, ["duration"])
    assert removed == 4
    assert len(cleaned) == 1


# Errors


def test_not_a_data_frame_raises_error():
    with pytest.raises(TypeError, match="DataFrame"):
        drop_columns_and_duplicates([[30, 100], [30, 250]], ["duration"])


def test_missing_column_raises_error(clients):
    with pytest.raises(ValueError, match="balance"):
        drop_columns_and_duplicates(clients, ["balance"])

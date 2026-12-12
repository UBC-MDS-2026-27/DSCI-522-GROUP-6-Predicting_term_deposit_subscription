import pandas as pd
import pytest

from src.summarize_subscription_rates import summarize_subscription_rates


@pytest.fixture
def clients():
    return pd.DataFrame(
        {
            "housing": ["yes", "yes", "no", "no", "no"],
            "loan": ["no", "no", "no", "yes", "yes"],
            "y": ["no", "yes", "yes", "yes", "no"],
        }
    )


# Normal cases


def test_calculates_the_rate_for_each_level(clients):
    result = summarize_subscription_rates(clients, ["housing"])
    rates = result.set_index("category")["rate"]
    assert rates["yes"] == pytest.approx(0.5)
    assert rates["no"] == pytest.approx(2 / 3)


def test_counts_the_clients_in_each_level(clients):
    result = summarize_subscription_rates(clients, ["housing"])
    counts = result.set_index("category")["n"]
    assert counts["yes"] == 2
    assert counts["no"] == 3


def test_summarizes_several_columns_in_order(clients):
    result = summarize_subscription_rates(clients, ["loan", "housing"])
    assert result["feature"].tolist() == ["loan", "loan", "housing", "housing"]
    assert result["n"].sum() == 2 * len(clients)


def test_uses_a_different_target_and_positive_value(clients):
    result = summarize_subscription_rates(
        clients, ["housing"], target="loan", positive="yes"
    )
    rates = result.set_index("category")["rate"]
    assert rates["no"] == pytest.approx(2 / 3)
    assert rates["yes"] == pytest.approx(0.0)


def test_does_not_change_the_data(clients):
    before = clients.copy()
    summarize_subscription_rates(clients, ["housing"])
    pd.testing.assert_frame_equal(clients, before)


# Edge cases


def test_no_columns_gives_an_empty_table(clients):
    result = summarize_subscription_rates(clients, [])
    assert result.empty
    assert list(result.columns) == ["feature", "category", "rate", "n"]


def test_a_level_with_one_client(clients):
    one = pd.DataFrame({"job": ["admin."], "y": ["yes"]})
    result = summarize_subscription_rates(one, ["job"])
    assert result["rate"].tolist() == [1.0]
    assert result["n"].tolist() == [1]


def test_no_client_subscribed(clients):
    nobody = clients.assign(y="no")
    result = summarize_subscription_rates(nobody, ["housing"])
    assert (result["rate"] == 0).all()


# Errors


def test_not_a_data_frame_raises_error():
    with pytest.raises(TypeError, match="DataFrame"):
        summarize_subscription_rates([["yes", "no"]], ["housing"])


def test_missing_column_raises_error(clients):
    with pytest.raises(ValueError, match="balance"):
        summarize_subscription_rates(clients, ["balance"])


def test_missing_target_raises_error(clients):
    with pytest.raises(ValueError, match="outcome"):
        summarize_subscription_rates(clients, ["housing"], target="outcome")

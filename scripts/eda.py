r"""Explore the training data and save the tables and figures for the report.

Makes the exploratory data analysis (EDA) outputs from the training data only:
the "unknown" values and the poutcome vs pdays comparison, the target class
balance, summaries of the numeric and categorical features, subscription rates
by feature level, and boxplots of the numeric features by outcome.

Reads:
    data/processed/bank_train.csv (--training-data)

Writes to results/tables/ (--table-to):
    unknown_counts.csv, unknown_poutcome.csv, target_counts.csv,
    numeric_summary.csv, categorical_summary.csv, subscription_rates.csv,
    numeric_by_outcome.csv

Writes to results/figures/ (--figure-to):
    target_distribution.png, binary_feature_rates.png,
    categorical_3_4_rates.png, categorical_many_rates.png,
    poutcome_rates.png, numeric_boxplots.png

Example:
    uv run python scripts/eda.py --training-data data/processed/bank_train.csv \
        --table-to results/tables --figure-to results/figures

"""

import os
import sys

import altair as alt
import click
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.summarize_subscription_rates import summarize_subscription_rates  # noqa: E402


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data CSV, e.g. data/processed/bank_train.csv.",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the tables in (created if it does not exist).",
)
@click.option(
    "--figure-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the figures in (created if it does not exist).",
)
def main(training_data, table_to, figure_to):
    """Make the exploratory tables and figures for the report."""
    os.makedirs(table_to, exist_ok=True)
    os.makedirs(figure_to, exist_ok=True)

    bank_train = pd.read_csv(training_data)

    # Table 2: "unknown" values
    unknown_counts = (bank_train == "unknown").sum()
    unknown_counts = unknown_counts[unknown_counts > 0]

    unknown_table = pd.DataFrame(
        {
            "Number of unknown values": unknown_counts,
            "Percent of training rows": (unknown_counts / len(bank_train) * 100).round(
                1
            ),
        }
    ).rename(
        index={
            "job": "Job",
            "education": "Education",
            "contact": "Contact type",
            "poutcome": "Previous campaign outcome",
        }
    )
    unknown_table.index.name = "Variable"
    unknown_table.to_csv(os.path.join(table_to, "unknown_counts.csv"))

    # Table 3: poutcome vs pdays
    unknown_poutcome = bank_train[bank_train["poutcome"] == "unknown"]
    n_unknown = len(unknown_poutcome)
    n_not_contacted = (unknown_poutcome["pdays"] == -1).sum()

    unknown_poutcome_table = pd.DataFrame(
        {
            "Unknown previous outcome": [n_unknown],
            "Not previously contacted": [n_not_contacted],
            "Percent": [round(n_not_contacted / n_unknown * 100, 2)],
        },
        index=["Training set"],
    )
    unknown_poutcome_table.to_csv(os.path.join(table_to, "unknown_poutcome.csv"))

    # Table 4: target classes
    target_counts = (
        bank_train["y"]
        .value_counts()
        .rename_axis("subscribed")
        .reset_index(name="count")
    )
    target_counts["percent"] = (target_counts["count"] / len(bank_train) * 100).round(1)

    target_table = target_counts.set_index("subscribed").rename(
        index={"no": "Did not subscribe", "yes": "Subscribed"},
        columns={"count": "Number of clients", "percent": "Percent of training rows"},
    )
    target_table.index.name = "Outcome"
    target_table.to_csv(os.path.join(table_to, "target_counts.csv"))

    # Figure 1: class balance
    target_chart = (
        alt.Chart(target_counts)
        .mark_bar()
        .encode(
            x=alt.X(
                "subscribed:N",
                title="Subscribed to term deposit",
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y("count:Q", title="Number of clients"),
            color=alt.Color("subscribed:N", legend=None),
        )
        .properties(width=150, height=250)
    )
    target_chart.save(
        os.path.join(figure_to, "target_distribution.png"), scale_factor=2
    )

    # Table 5: numeric summary
    summary_cols = ["age", "balance", "campaign", "pdays", "previous"]

    num_summary = (
        bank_train[summary_cols]
        .describe()
        .T[["mean", "50%", "min", "max"]]
        .round(1)
        .rename(
            index={
                "age": "Age (years)",
                "balance": "Balance (euros)",
                "campaign": "Campaign contacts",
                "pdays": "Days since previous contact",
                "previous": "Contacts before this campaign",
            },
            columns={
                "mean": "Mean",
                "50%": "Median",
                "min": "Minimum",
                "max": "Maximum",
            },
        )
    )
    num_summary.index.name = "Feature"
    num_summary.to_csv(os.path.join(table_to, "numeric_summary.csv"))

    # Table 6: categorical summary
    cat_cols = [
        "job",
        "marital",
        "education",
        "default",
        "housing",
        "loan",
        "contact",
        "month",
        "poutcome",
    ]

    cat_summary = (
        pd.DataFrame(
            {
                "Feature": cat_cols,
                "Levels": [bank_train[col].nunique() for col in cat_cols],
                "Most common level": [
                    bank_train[col].value_counts().index[0] for col in cat_cols
                ],
                "Most common %": [
                    round(bank_train[col].value_counts(normalize=True).iloc[0] * 100, 1)
                    for col in cat_cols
                ],
                "Has 'unknown'": [
                    "unknown" in bank_train[col].unique() for col in cat_cols
                ],
            }
        )
        .set_index("Feature")
        .rename(
            index={
                "job": "Job",
                "marital": "Marital status",
                "education": "Education",
                "default": "Has credit in default",
                "housing": "Has housing loan",
                "loan": "Has personal loan",
                "contact": "Contact type",
                "month": "Last contact month",
                "poutcome": "Previous campaign outcome",
            }
        )
    )
    cat_summary["Has 'unknown'"] = cat_summary["Has 'unknown'"].map(
        {True: "Yes", False: "No"}
    )
    cat_summary.to_csv(os.path.join(table_to, "categorical_summary.csv"))

    # Shared setup for Figures 2-4
    bank_train_eda = bank_train.assign(
        previously_contacted=(bank_train["pdays"] != -1).map({True: "yes", False: "no"})
    )

    feature_labels = {
        "housing": "Housing loan",
        "loan": "Personal loan",
        "default": "Credit in default",
        "previously_contacted": "Previously contacted",
        "contact": "Contact type",
        "education": "Education",
        "marital": "Marital status",
        "poutcome": "Previous campaign outcome",
        "month": "Last contact month",
        "job": "Job",
    }

    # Figures 2-4: subscription rate by feature level, one chart per group
    rate_figures = [
        # (file name, features, width of each panel, height of each panel)
        (
            "binary_feature_rates.png",
            ["housing", "loan", "default", "previously_contacted"],
            120,
            100,
        ),
        (
            "categorical_3_4_rates.png",
            ["contact", "education", "marital", "poutcome"],
            100,
            100,
        ),
        ("categorical_many_rates.png", ["month", "job"], 100, 220),
    ]

    rate_tables = []

    for file_name, columns, width, height in rate_figures:
        rates = summarize_subscription_rates(bank_train_eda, columns)
        rates["feature"] = rates["feature"].map(feature_labels)
        n_text = rates["n"].map("{:,}".format)
        rates["label"] = rates["category"] + " (n=" + n_text + ")"
        rate_tables.append(rates[["feature", "category", "rate", "n"]])
        # binary features: "no" first, then "yes"; other figures: by rate
        bar_order = "ascending" if file_name == "binary_feature_rates.png" else "-x"

        rate_chart = (
            alt.Chart(rates)
            .mark_bar()
            .encode(
                x=alt.X("rate:Q", title="Subscription rate", axis=alt.Axis(format="%")),
                y=alt.Y("label:N", sort=bar_order, title=None),
            )
            .properties(width=width, height=height)
            .facet(facet=alt.Facet("feature:N", title=None), columns=2)
            .resolve_scale(y="independent")
        )
        rate_chart.save(os.path.join(figure_to, file_name), scale_factor=2)

    subscription_rates = pd.concat(rate_tables)
    subscription_rates.to_csv(
        os.path.join(table_to, "subscription_rates.csv"), index=False
    )

    # Figure 5: previous campaign outcome vs baseline
    baseline = (bank_train["y"] == "yes").mean()
    poutcome_rate = summarize_subscription_rates(bank_train, ["poutcome"])
    n_text = poutcome_rate["n"].map("{:,}".format)
    poutcome_rate["label"] = poutcome_rate["category"] + " (n=" + n_text + ")"
    # labels start at the baseline at the earliest, so the line never crosses one
    poutcome_rate["label_x"] = poutcome_rate["rate"].clip(lower=baseline)
    order = poutcome_rate.sort_values("rate", ascending=False)["label"].tolist()

    poutcome_chart = (
        alt.Chart(poutcome_rate)
        .mark_bar()
        .encode(
            x=alt.X("rate:Q", title="Subscription rate", axis=alt.Axis(format="%")),
            y=alt.Y("label:N", sort=order, title="Previous campaign outcome"),
        )
        .properties(width=200, height=200)
    )
    baseline_rule = (
        alt.Chart(alt.Data(values=[{"b": baseline}]))
        .mark_rule(strokeDash=[4, 4])
        .encode(x="b:Q")
    )
    labels = (
        alt.Chart(poutcome_rate)
        .mark_text(align="left", dx=6, color="black")
        .encode(
            x=alt.X("label_x:Q"),
            y=alt.Y("label:N", sort=order),
            text=alt.Text("rate:Q", format=".0%"),
        )
    )
    final_poutcome_chart = poutcome_chart + baseline_rule + labels
    final_poutcome_chart.save(
        os.path.join(figure_to, "poutcome_rates.png"), scale_factor=2
    )

    # Figure 6: numeric features by outcome
    num_cols = ["age", "balance", "campaign", "previous"]

    num_df = bank_train.melt(
        id_vars="y", value_vars=num_cols, var_name="feature", value_name="value"
    )
    num_labels = {
        "age": "Age (years)",
        "balance": "Balance (euros)",
        "campaign": "Contacts in this campaign",
        "previous": "Contacts before this campaign",
    }
    num_df["feature"] = num_df["feature"].map(num_labels)

    # Quartiles behind Figure 6, so the report text can quote them
    numeric_by_outcome = (
        num_df.groupby(["feature", "y"])["value"]
        .quantile([0.25, 0.5, 0.75])
        .unstack()
        .rename(columns={0.25: "Q1", 0.5: "Median", 0.75: "Q3"})
    )
    numeric_by_outcome.to_csv(os.path.join(table_to, "numeric_by_outcome.csv"))

    # the data has more than 5000 rows, so Altair needs vegafusion
    alt.data_transformers.enable("vegafusion")

    num_chart = (
        alt.Chart(num_df)
        .mark_boxplot(outliers=False)
        .encode(
            x=alt.X("y:N", title="Subscribed", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("value:Q", title=None),
            color=alt.Color("y:N", legend=None),
        )
        .properties(width=120, height=100)
        .facet(facet=alt.Facet("feature:N", title=None), columns=2)
        .resolve_scale(y="independent")
    )
    num_chart.save(os.path.join(figure_to, "numeric_boxplots.png"), scale_factor=2)


if __name__ == "__main__":
    main()

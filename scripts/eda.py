"""Explore the training data.

Saves the exploratory tables (Tables 2-6) and figures (Figures 1-6) used in the report.

Reads: data/processed/bank_train.csv
Writes: tables to results/tables/, figures to results/figures/
Owner: Muhaimin (see issue #66)
"""

import os

import altair as alt
import click
import pandas as pd


def subscription_rate(df, col):
    return(
        df.assign(subscribed=(df["y"]=="yes"))
        .groupby(col)["subscribed"].mean()
        .reset_index(name="rate")
    )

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
            "Percent of training rows": (
                unknown_counts / len(bank_train) * 100
            ).round(1),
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



if __name__ == "__main__":
    main()
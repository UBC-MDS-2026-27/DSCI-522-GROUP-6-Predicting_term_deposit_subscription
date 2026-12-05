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


if __name__ == "__main__":
    main()
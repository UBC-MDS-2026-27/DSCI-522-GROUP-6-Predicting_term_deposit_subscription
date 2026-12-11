r"""Download and extract the Bank Marketing data set from UCI.

Downloads the zip file, extracts only bank.zip from it, and then extracts
only bank-full.csv and bank-names.txt from bank.zip.

Reads: the UCI URL (given with --url)
Writes: bank-full.csv and bank-names.txt (plus the two zip files) to the
        --write-to folder
Owner: Abdul (see issue #68)

Example:
    docker compose run --rm analysis-env uv run python scripts/download_data.py \
        --url https://archive.ics.uci.edu/static/public/222/bank+marketing.zip \
        --write-to data/raw
"""

import os
import zipfile

import click
import requests

# the only files we use from bank.zip
FILES_WE_USE = ["bank-full.csv", "bank-names.txt"]


@click.command()
@click.option(
    "--url",
    type=str,
    required=True,
    help="URL of the UCI Machine Learning Repository zip file to download.",
)
@click.option(
    "--write-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the raw data in (created if it doesn't exist).",
)
def main(url, write_to):
    """Download the bank marketing zip archive and extract the data."""
    response = requests.get(url, timeout=60)
    response.raise_for_status()  # stop with an error if the download failed

    os.makedirs(write_to, exist_ok=True)
    zip_path = os.path.join(write_to, os.path.basename(url))
    with open(zip_path, "wb") as f:
        f.write(response.content)

    # stop with an error if the download is not a zip file
    if not zipfile.is_zipfile(zip_path):
        raise click.ClickException(f"The file at {url} is not a zip archive.")

    # the outer archive also has bank-additional.zip, which we don't use
    with zipfile.ZipFile(zip_path) as z:
        if "bank.zip" not in z.namelist():
            raise click.ClickException(f"bank.zip was not found inside {zip_path}.")
        z.extract("bank.zip", write_to)

    # bank.zip also has bank.csv (a smaller sample of bank-full.csv),
    # which we don't use, so extract only the two files we need
    inner_zip = os.path.join(write_to, "bank.zip")
    with zipfile.ZipFile(inner_zip) as z:
        missing = [name for name in FILES_WE_USE if name not in z.namelist()]
        if missing:
            raise click.ClickException(
                f"These files were not found inside bank.zip: {', '.join(missing)}"
            )
        for name in FILES_WE_USE:
            z.extract(name, write_to)

    # stop with an error if the data file we need is not in the zip
    data_path = os.path.join(write_to, "bank-full.csv")
    if not os.path.isfile(data_path):
        raise click.ClickException(
            f"Expected {data_path} after extracting, but it was not found."
        )


if __name__ == "__main__":
    main()

# Predicting Term Deposit Subscription

## Authors

- Abdulrahman Aleid
- Ahmed Muhaimin Choudhury
- David Wu

This is a data analysis project for DSCI 522 in the Master of Data Science (MDS) program at the University of British Columbia (UBC).

## Summary

In this project, we asked whether we can predict if a bank client will subscribe to a term deposit, using the information in the data set about the client and the contact, but not the call duration, which is only known after the call. We used the [Bank Marketing data set](https://archive.ics.uci.edu/dataset/222/bank+marketing) from the UCI Machine Learning Repository, which contains data from phone marketing campaigns of a Portuguese bank.

Only about 11.7% of the clients in the data subscribed, so a model that always predicts "no" is already about 88% accurate. We therefore focused on precision and recall rather than accuracy. We compared a Dummy Classifier, Logistic Regression and K-Nearest Neighbours with 5-fold cross-validation, and chose Logistic Regression because it had a higher validation precision than KNN and a much smaller gap between its training and validation F1 scores, which suggests it overfits less. On the unseen test set, it had a precision of 0.597 and a recall of 0.177: when it predicts that a client will subscribe, it is correct about 59.7% of the time, about five times the overall subscription rate, but it finds only about 18% of the clients who actually subscribe.

These results suggest that the model could help a bank decide which clients to call first, so that fewer calls are spent on clients who are unlikely to subscribe. However, because it misses most of the clients who would subscribe, further work, such as handling the class imbalance, is needed before it is used to decide who to call.

## Report
The project website is at [https://ubc-mds-2026-27.github.io/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/](https://ubc-mds-2026-27.github.io/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/). The final report can be found [here](https://ubc-mds-2026-27.github.io/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/reports/term_deposit_subscription_predictor_report.html), or as a [PDF](https://ubc-mds-2026-27.github.io/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/reports/term_deposit_subscription_predictor_report.pdf).

## How to run the analysis
To make our results easy to reproduce, all of the software for this project is packaged in a Docker image called [muhighmin/dsci-522-group-6-predicting_term_deposit_subscription](https://hub.docker.com/r/muhighmin/dsci-522-group-6-predicting_term_deposit_subscription). This means the only tools you need on your own computer are Git and Docker Desktop.

### 1. Install the required software
Download and install [Git](https://git-scm.com/) and [Docker Desktop](https://docs.docker.com/get-docker/) for your operating system. If you are using Windows, make sure to use Git Bash. Docker Desktop must be running before you run the commands in steps 4 to 6, or they will fail with a connection error.

### 2. Get a copy of the project
Open a terminal and run:

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription.git

cd DSCI-522-GROUP-6-Predicting_term_deposit_subscription
```

Every command after this point should be run inside this directory.

### 3. Set up ssh and Git (first time only)
When the container starts, it reads two files from your computer: your public ssh key, so that tools like Positron can log in to it over ssh without a password, and your Git settings, so that commits you make in the container count as yours.

To see if you already have an ssh key, run `ls ~/.ssh/id_ed25519.pub`. If you get a "No such file" message, create one with the command below and accept the defaults by pressing Enter at each question:

```bash
ssh-keygen -t ed25519
```

To check your Git settings, run `git config --global user.name` and `git config --global user.email`. If either prints nothing, set them:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Both files must exist before you run the commands in steps 5 and 6.

### 4. Pull the Docker image
The command below downloads our project's image from Docker Hub. It may take a few minutes the first time.

```bash
docker compose pull
```

### 5. Run the analysis and build the website
The whole analysis runs with one command, using the `Makefile` in this repository:

```bash
docker compose run --rm analysis-env make all
```

This downloads the raw data from the UCI Machine Learning Repository (you need an Internet connection), validates it against our 11 data validation checks, splits it into training and test sets, creates the exploratory data analysis (EDA) tables and figures, compares the models with cross-validation, evaluates the final model on the test set, and builds the project website. If the data fails any validation check, the analysis stops with an error. The results are written to `data/` and `results/`, and the website to `docs/`: the homepage is `docs/index.html`, and the report is `docs/reports/term_deposit_subscription_predictor_report.html` and `docs/reports/term_deposit_subscription_predictor_report.pdf`. GitHub Pages publishes `docs/`.

If you run `make all` again, it only reruns the steps whose inputs have changed. To remove the generated files and start again from scratch, run the command below, then run `make all` again to regenerate the analysis and the report:

```bash
docker compose run --rm analysis-env make clean
```

The `Makefile` lists each script and its options. To see what an option means, run the script with `--help`, for example `docker compose run --rm analysis-env uv run python scripts/eda.py --help`.

### 6. Run the tests
The functions in `src/` have unit tests in `tests/`. To run them:

```bash
docker compose run --rm analysis-env uv run python -m pytest
```

## Contributing
To set up a development environment, add a new package or update the published report, follow the steps in [CONTRIBUTING.md](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/blob/main/CONTRIBUTING.md).

## Dependencies

- [Docker](https://docs.docker.com/get-docker/)

Our image is built from the `Dockerfile` in this repository and includes Quarto, uv and Python. The Python packages we use are listed in `pyproject.toml`, and their exact versions are pinned in `uv.lock`.

## Licenses

The analysis report is licensed under the [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/). The software code is licensed under the MIT License. See [LICENSE.md](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/blob/main/LICENSE.md) for details.

## AI use

Our team used generative AI (Claude) as a tutor and reviewer during this project. We used it to explain Git, uv and Quarto workflows, to review our writing and code for mistakes, and to suggest fixes, which we then checked, tested and edited ourselves. All pull requests and issues were opened, reviewed and merged by team members, not by an AI tool.

We gave the AI tool the instructions in [CLAUDE.md](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/blob/main/CLAUDE.md), which asks it to act as a tutor that guides us with hints and explanations instead of doing the work for us.

Example prompts we used:

- "Check our CODE_OF_CONDUCT.md for spelling and grammar mistakes."
- "Are uv add vl-convert-python and quarto install tinytex both part of the environment setup?"
- "Why did our EDA disappear after the PR was merged?"
- "Why does make run eda.py several times, and how do we fix it?"

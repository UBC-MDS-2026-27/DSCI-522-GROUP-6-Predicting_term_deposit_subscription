# Makefile for the term deposit subscription analysis.
#
# Run it inside the container, from the root of this repository:
#	docker compose run --rm analysis-env make all
# Each rule names the file it makes (the target), the files it needs
# (the input data, the script and the files the script imports),
# and the command that makes it. Make only reruns a command when the
# target is missing, or older than one of the files it needs.
# The commands start with `uv run`, so they use the project's Python
# environment inside the container.

# These targets are names for groups of steps, not files
.PHONY : all clean publish

# Run the whole analysis, render the report and publish it to docs/.
# It is the first target, so plain `make` runs it too.
all : publish

# 1. Download the raw data (a zip archive) from the UCI Machine Learning
# Repository and extract it in data/raw/. We only use bank-full.csv from it.
data/raw/bank-full.csv : scripts/download_data.py
	uv run python scripts/download_data.py \
		--url https://archive.ics.uci.edu/static/public/222/bank+marketing.zip \
		--write-to data/raw

# 2. Validate the raw data against the 11 checklist items, drop duration,
# and split it into a training set and a test set. One command makes
# all three files, so all three are targets.
# `&:` (a grouped target) means one run of the command makes all the
# targets before it, so Make runs it once, not once per target.
data/processed/bank_train.csv data/processed/bank_test.csv results/tables/data_checks.csv &: \
    data/raw/bank-full.csv scripts/validate_split_data.py src/find_correlated_pairs.py src/drop_columns_and_duplicates.py
	uv run python scripts/validate_split_data.py \
		--raw-data data/raw/bank-full.csv \
		--data-to data/processed \
		--table-to results/tables \
		--seed 522

# 3. Exploratory data analysis on the training data: tables and figures.
results/tables/unknown_counts.csv results/tables/unknown_poutcome.csv \
results/tables/target_counts.csv results/tables/numeric_summary.csv \
results/tables/categorical_summary.csv results/tables/subscription_rates.csv \
results/tables/numeric_by_outcome.csv \
results/figures/target_distribution.png results/figures/binary_feature_rates.png \
results/figures/categorical_3_4_rates.png results/figures/categorical_many_rates.png \
results/figures/poutcome_rates.png results/figures/numeric_boxplots.png &: \
        data/processed/bank_train.csv scripts/eda.py src/summarize_subscription_rates.py
	uv run python scripts/eda.py \
		--training-data data/processed/bank_train.csv \
		--table-to results/tables \
		--figure-to results/figures

# 4. Compare the models with cross-validation and fit the final Logistic
# Regression on the training data. The model uses transform_pdays from
# src/transform_pdays.py, so that file is a dependency too.
results/models/bank_logreg.pickle results/tables/cv_dummy.csv \
results/tables/cv_logreg.csv results/tables/cv_knn.csv \
results/tables/cv_comparison.csv &: \
    data/processed/bank_train.csv scripts/fit_model.py src/transform_pdays.py \
    src/cross_validate_model.py
	uv run python scripts/fit_model.py \
		--training-data data/processed/bank_train.csv \
		--model-to results/models \
		--table-to results/tables \
		--seed 123

# 5. Evaluate the final model on the test data: the test scores and the
# confusion matrix. Loading the model needs transform_pdays from
# src/transform_pdays.py.
results/tables/test_scores.csv results/tables/confusion_matrix.csv &: \
    data/processed/bank_test.csv results/models/bank_logreg.pickle \
    scripts/evaluate_model.py src/transform_pdays.py
	uv run python scripts/evaluate_model.py \
		--test-data data/processed/bank_test.csv \
		--model-from results/models/bank_logreg.pickle \
		--table-to results/tables

# 6. Render the report to HTML and PDF. It depends on its source, the
# Quarto settings, bibliography and every table and figure it reads.
reports/term_deposit_subscription_predictor_report.html \
reports/term_deposit_subscription_predictor_report.pdf &: \
    reports/term_deposit_subscription_predictor_report.qmd _quarto.yml \
	reports/references.bib \
    results/tables/data_checks.csv results/tables/unknown_counts.csv \
    results/tables/unknown_poutcome.csv results/tables/target_counts.csv \
    results/tables/numeric_summary.csv results/tables/categorical_summary.csv \
    results/tables/subscription_rates.csv results/tables/numeric_by_outcome.csv \
    results/tables/cv_dummy.csv results/tables/cv_logreg.csv \
    results/tables/cv_knn.csv results/tables/cv_comparison.csv \
    results/tables/test_scores.csv results/tables/confusion_matrix.csv \
    results/figures/target_distribution.png results/figures/binary_feature_rates.png \
    results/figures/categorical_3_4_rates.png results/figures/categorical_many_rates.png \
    results/figures/poutcome_rates.png results/figures/numeric_boxplots.png
	uv run quarto render reports/term_deposit_subscription_predictor_report.qmd

# 7. Publish the report on GitHub Pages, which serves the docs/ folder:
# copy the rendered HTML report to docs/index.html and the PDF report
# next to it. The .nojekyll file tells GitHub Pages to serve the files
# as they are. Commit and push docs/ after this runs.
publish : docs/index.html \
    docs/term_deposit_subscription_predictor_report.pdf

docs/index.html : reports/term_deposit_subscription_predictor_report.html
	mkdir -p docs
	cp reports/term_deposit_subscription_predictor_report.html docs/index.html
	touch docs/.nojekyll

docs/term_deposit_subscription_predictor_report.pdf : reports/term_deposit_subscription_predictor_report.pdf
	mkdir -p docs
	cp reports/term_deposit_subscription_predictor_report.pdf docs/term_deposit_subscription_predictor_report.pdf

# Delete everything the pipeline made, so `make all` starts from scratch.
# It keeps docs/, because GitHub Pages serves the published report from it:
# the next `make all` replaces it.
clean :
	rm -rf data/raw/* data/processed/*
	rm -rf results
	rm -f reports/term_deposit_subscription_predictor_report.html
	rm -f reports/term_deposit_subscription_predictor_report.pdf
# Changelog

Fixes made in response to feedback for Milestone 4.

| Feedback | Given by | Change | Link |
|---|---|---|---|
| Many references were missing from the report. The introduction's background claims about term deposits and bank telemarketing lacked citations, and the software packages VegaFusion, vl-convert-python, and PyArrow were used without references. | TA, Milestone 1 (5.6) | Added citations for the Bank Marketing dataset and relevant background claims, along with references for VegaFusion, vl-convert-python, and PyArrow. Used a .bib bibliography with Quarto @key citations for consistent reference formatting. | [PR95](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/pull/95) |
| The Methods section did not clearly justify dropping the day feature or state the model selection criteria upfront, especially why Logistic Regression was selected over KNN despite KNN's higher F1 and recall. | TA, Milestone 1 (5.3) | Clarified the rationale for comparing Logistic Regression and KNN, stated validation precision and the training-validation F1 gap as model selection criteria, explained the lack of systematic hyperparameter tuning, and connected the precision-based choice to the recall limitation. The justification for excluding day remains to be addressed separately. | [PR98](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/pull/98) |

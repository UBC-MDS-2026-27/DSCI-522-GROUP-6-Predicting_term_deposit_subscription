# Changelog

Fixes made in response to feedback for Milestone 4.

| Feedback | Given by | Change | Link |
|---|---|---|---|
| TA M1 5.3 | TA | Clarified the rationale for comparing Logistic Regression and KNN, explained the precision-based model selection and its trade-off with recall, documented why hyperparameter tuning was not performed, and referenced the cross-validation comparison table. | [PR98](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/pull/98) |
| After `duration` is dropped, 16 rows become duplicates, so the same row could be in both the training and the test set | Peer review ([@Plentymercies](https://github.com/Plentymercies)) | Remove the rows that become duplicates before the train/test split, using a new tested function (`src/drop_columns_and_duplicates.py`); Table 1 now reports both duplicate counts, and the report explains them | [#99](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-6-Predicting_term_deposit_subscription/issues/99) |

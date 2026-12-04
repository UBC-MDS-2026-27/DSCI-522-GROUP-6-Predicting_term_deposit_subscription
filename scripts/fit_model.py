"""Compare models with cross-validation and fit the final model.

Runs 5-fold cross-validation for a Dummy Classifier, Logistic Regression and
K-Nearest Neighbours, saves the results (Tables 7-10), and fits the final
Logistic Regression model on all the training data.

Reads: data/processed/bank_train.csv
Writes: results/models/bank_logreg.pickle, tables to results/tables/
Owner: David (see issue #67)
"""
"""Shared preprocessing for the model scripts.

Contains transform_pdays, which turns pdays into a binary previously_contacted
feature. It is imported by fit_model.py and evaluate_model.py (not run on its
own), so the saved model can be loaded in a different script.

Owner: David (see issue #67)
"""
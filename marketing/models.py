"""Snapshot-based classification experiments with held-out customers."""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .analysis import customer_features


def evaluate_snapshot(lines, cutoff, horizon=90):
    """Predict future spend bands and observed time-to-next-order bands.

    Features precede the cutoff. Spend labels use the following horizon days.
    Next-order labels require a later observed purchase and are censored otherwise.
    """
    cutoff = pd.Timestamp(cutoff)
    if lines["date"].max() < cutoff + pd.Timedelta(days=horizon):
        raise ValueError("Insufficient follow-up for the requested horizon")
    features = customer_features(lines, cutoff)
    future = lines[(lines["date"] > cutoff) &
                   (lines["date"] <= cutoff + pd.Timedelta(days=horizon))]
    spend = future.groupby("CustomerID")["revenue"].sum().reindex(features.index, fill_value=0)
    train_ids, test_ids = train_test_split(features.index, test_size=0.3, random_state=42)
    low, high = spend.loc[train_ids].quantile([1/3, 2/3])
    if low == high:
        raise ValueError("Spend quantiles coincide; choose business thresholds")
    bands = pd.Series(np.select([spend <= low, spend <= high], ["Low", "Medium"], default="High"), index=spend.index)
    value = _evaluate(features.loc[train_ids], features.loc[test_ids], bands.loc[train_ids], bands.loc[test_ids])
    # Only customers with an observed subsequent purchase have an interval label.
    next_date = lines[lines["date"] > cutoff].groupby("CustomerID")["date"].min().reindex(features.index)
    days = (next_date - cutoff).dt.days.dropna()
    labels = pd.cut(days, [-1, 30, 60, 90, np.inf], labels=["0-30", "31-60", "61-90", "91+"]).astype(str)
    if len(days) < 20:
        raise ValueError("Too few observed repeat purchases")
    a, b = train_test_split(days.index, test_size=0.3, random_state=42)
    next_order = _evaluate(features.loc[a], features.loc[b], labels.loc[a], labels.loc[b])
    return {"future_spend": value, "next_purchase": next_order,
            "spend_thresholds": [float(low), float(high)]}


def _evaluate(x_train, x_test, y_train, y_test):
    if y_train.nunique() < 2:
        raise ValueError("Training labels need at least two classes")
    model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                          LogisticRegression(max_iter=1000, class_weight="balanced"))
    baseline = DummyClassifier(strategy="most_frequent").fit(x_train, y_train)
    model.fit(x_train, y_train)
    pred = model.predict(x_test)
    return {"train_customers": len(x_train), "test_customers": len(x_test),
            "balanced_accuracy": float(balanced_accuracy_score(y_test, pred)),
            "baseline_balanced_accuracy": float(balanced_accuracy_score(y_test, baseline.predict(x_test))),
            "report": classification_report(y_test, pred, output_dict=True, zero_division=0)}


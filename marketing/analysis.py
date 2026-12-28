"""Descriptive marketing metrics, segments and basket associations."""
import pandas as pd


def monthly_kpis(lines, spend):
    """Count distinct orders and customers at their proper grain."""
    x = lines.copy()
    x["month"] = x["date"].dt.to_period("M")
    first = x.groupby("CustomerID")["date"].transform("min").dt.to_period("M")
    x["new_customer"] = x["month"].eq(first)
    totals = x.groupby("month").agg(
        revenue=("revenue", "sum"), invoice=("invoice", "sum"),
        orders=("order_key", "nunique"), customers=("CustomerID", "nunique"),
        quantity=("Quantity", "sum"), discount=("discount", "sum"),
        tax=("tax", "sum"), delivery=("delivery", "sum"))
    new = x[x["new_customer"]].groupby("month").agg(
        new_customers=("CustomerID", "nunique"), new_revenue=("revenue", "sum"))
    totals = totals.join(new).fillna({"new_customers": 0, "new_revenue": 0})
    totals["existing_customers"] = totals["customers"] - totals["new_customers"]
    totals["existing_revenue"] = totals["revenue"] - totals["new_revenue"]
    totals["aov"] = totals["revenue"] / totals["orders"]
    monthly_spend = spend.assign(month=spend["date"].dt.to_period("M")).groupby("month")["spend"].sum(min_count=1)
    totals = totals.join(monthly_spend.rename("marketing_spend"))
    totals["spend_share"] = totals["marketing_spend"] / totals["revenue"].replace(0, float("nan"))
    totals["delivery_share"] = totals["delivery"] / totals["revenue"].replace(0, float("nan"))
    return totals


def customer_features(lines, as_of):
    """Compute features using only transactions on or before the cutoff."""
    x = lines[lines["date"].le(pd.Timestamp(as_of))]
    if x.empty:
        raise ValueError("No transactions before cutoff")
    f = x.groupby("CustomerID").agg(
        last_date=("date", "max"), frequency=("order_key", "nunique"),
        monetary=("revenue", "sum"), quantity=("Quantity", "sum"),
        categories=("Product_Category", "nunique"))
    f["recency"] = (pd.Timestamp(as_of) - f.pop("last_date")).dt.days
    return f[["recency", "frequency", "monetary", "quantity", "categories"]]


def rfm_segments(features):
    """Relative tercile scores. Rank ties consistently before binning."""
    f = features.copy()
    for col, label, ascending in [("recency", "r", False), ("frequency", "f", True), ("monetary", "m", True)]:
        ranks = f[col].rank(method="average", ascending=ascending, pct=True)
        f[label] = (ranks.mul(3).apply(lambda v: int(min(3, max(1, __import__('math').ceil(v)))))).astype(int)
    score = f[["r", "f", "m"]].sum(axis=1)
    f["segment"] = pd.cut(score, bins=[2, 4, 6, 7, 9],
                          labels=["Standard", "Silver", "Gold", "Premium"])
    return f


def cluster_customers(features, k=4):
    """Standardize log-transformed RFM features before K-Means."""
    import numpy as np
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    if len(features) < k:
        raise ValueError("Need at least k customers")
    x = np.log1p(features[["recency", "frequency", "monetary"]])
    scaled = StandardScaler().fit_transform(x)
    labels = KMeans(n_clusters=k, random_state=42, n_init=10).fit_predict(scaled)
    return features.assign(cluster=labels)


def cohort_retention(lines):
    """Rows are first-purchase months, columns are months since acquisition."""
    x = lines[["CustomerID", "date"]].drop_duplicates().copy()
    x["month"] = x["date"].dt.to_period("M")
    x["cohort"] = x.groupby("CustomerID")["month"].transform("min")
    x["age"] = (x["month"].astype("int64") - x["cohort"].astype("int64"))
    counts = x.groupby(["cohort", "age"])["CustomerID"].nunique().unstack()
    return counts.div(counts[0], axis=0)


def basket_rules(lines, min_support=0.01, min_confidence=0.3):
    """Calculate pairwise support, confidence and lift from distinct orders."""
    from itertools import combinations
    from collections import Counter
    baskets = lines.groupby("order_key")["Product_SKU"].agg(lambda s: set(s.dropna()))
    n = len(baskets)
    singles = Counter(item for basket in baskets for item in basket)
    pairs = Counter(pair for basket in baskets for pair in combinations(sorted(basket), 2))
    rows = []
    for (a, b), count in pairs.items():
        support = count / n
        if support < min_support:
            continue
        for left, right in ((a, b), (b, a)):
            confidence = count / singles[left]
            lift = confidence / (singles[right] / n)
            if confidence >= min_confidence:
                rows.append((left, right, support, confidence, lift))
    return pd.DataFrame(rows, columns=["antecedent", "consequent", "support", "confidence", "lift"]).sort_values("lift", ascending=False)



def breakdowns(lines):
    """Return comparable KPI tables at several time and business grains."""
    x = lines.copy()
    x["month"] = x["date"].dt.to_period("M").astype(str)
    x["week"] = x["date"].dt.to_period("W-SUN").astype(str)
    x["weekday"] = x["date"].dt.day_name()
    dimensions = ["month", "week", "date", "weekday", "Product_Category", "Location"]
    result = {}
    for dimension in dimensions:
        table = x.groupby(dimension).agg(
            revenue=("revenue", "sum"), invoice=("invoice", "sum"),
            orders=("order_key", "nunique"), customers=("CustomerID", "nunique"),
            quantity=("Quantity", "sum"), discount=("discount", "sum"))
        table["aov"] = table["revenue"] / table["orders"]
        result[dimension] = table
    return result


def marketing_comparison(lines, spend):
    """Daily association only. Correlation does not identify causal lift."""
    revenue = lines.groupby("date")["revenue"].sum()
    return pd.concat([revenue, spend.set_index("date")["spend"]], axis=1).sort_index()

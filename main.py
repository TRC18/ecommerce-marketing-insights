"""Run the marketing analysis on local or fictional input data."""
import argparse
import json
from pathlib import Path

from marketing.analysis import (basket_rules, cluster_customers, cohort_retention,
                                customer_features, monthly_kpis, rfm_segments, breakdowns, marketing_comparison)
from marketing.data import load_lines, load_spend
from marketing.demo import generate
from marketing.models import evaluate_snapshot
from marketing.plots import plot_monthly


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data")
    parser.add_argument("--output", default="artifacts")
    parser.add_argument("--demo", action="store_true", help="Generate fictional inputs in the output folder")
    parser.add_argument("--cutoff", default="2019-06-30")
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    folder = Path(args.data)
    if args.demo:
        folder = out / "demo-data"
        generate(folder)
    lines, spend = load_lines(folder), load_spend(folder)
    kpis = monthly_kpis(lines, spend)
    kpis.to_csv(out / "monthly_kpis.csv")
    plot_monthly(kpis, out / "monthly.svg", "Fictional demo" if args.demo else "Local input data")
    for name, table in breakdowns(lines).items():
        table.to_csv(out / f"by_{name}.csv")
    daily = marketing_comparison(lines, spend)
    daily.to_csv(out / "daily_spend_revenue.csv")
    daily.corr(numeric_only=True).to_csv(out / "daily_correlation.csv")
    lines.groupby("Product_SKU").agg(quantity=("Quantity", "sum"),
        orders=("order_key", "nunique"), revenue=("revenue", "sum")).sort_values(
        "quantity", ascending=False).to_csv(out / "product_performance.csv")
    cohort_retention(lines).to_csv(out / "cohort_retention.csv")
    features = customer_features(lines, args.cutoff)
    segments = rfm_segments(features)
    segments.groupby("segment", observed=True).agg(
        customers=("monetary", "size"), mean_revenue=("monetary", "mean"),
        mean_recency=("recency", "mean"), mean_frequency=("frequency", "mean")
    ).to_csv(out / "rfm_profile.csv")
    clusters = cluster_customers(features)
    clusters.groupby("cluster").agg(customers=("monetary", "size"),
        mean_revenue=("monetary", "mean"), mean_recency=("recency", "mean"),
        mean_frequency=("frequency", "mean")).to_csv(out / "cluster_profile.csv")
    basket_rules(lines).to_csv(out / "basket_rules.csv", index=False)
    metrics = evaluate_snapshot(lines, args.cutoff)
    (out / "classification.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Processed {len(lines)} lines; {lines['unknown_discount'].sum()} used-coupon lines have unknown rates.")
    print(f"Aggregate outputs written to {out}")


if __name__ == "__main__":
    main()

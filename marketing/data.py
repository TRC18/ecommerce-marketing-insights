"""Load source tables and construct validated transaction-line measures."""
from pathlib import Path

import numpy as np
import pandas as pd


def _read(folder, stem):
    files = [folder / (stem + ext) for ext in (".csv", ".xlsx")]
    found = [p for p in files if p.is_file()]
    if len(found) != 1:
        raise ValueError(f"Expected exactly one CSV or XLSX for {stem}")
    path = found[0]
    frame = pd.read_csv(path) if path.suffix == ".csv" else pd.read_excel(path)
    frame.columns = frame.columns.str.strip()
    return frame


def load_lines(directory):
    """Return one row per sales line. Delivery is counted once per order."""
    folder = Path(directory)
    sales = _read(folder, "Online_Sales")
    customers = _read(folder, "CustomersData")
    coupons = _read(folder, "Discount_Coupon")
    tax = _read(folder, "Tax_amount")
    dates = sales["Transaction_Date"].astype(str)
    sales["date"] = pd.to_datetime(dates, format="%Y%m%d", errors="raise")
    sales["month_name"] = sales["date"].dt.strftime("%b")
    if sales[["CustomerID", "Transaction_ID", "date", "Product_Category"]].isna().any().any():
        raise ValueError("Sales keys must be complete")
    # Transaction IDs are reused across customers in the source.
    keys = ["CustomerID", "date", "Transaction_ID"]
    sales["order_key"] = pd.factorize(pd.MultiIndex.from_frame(sales[keys]))[0]
    if (sales.groupby("order_key")["Delivery_Charges"].nunique(dropna=False) != 1).any():
        raise ValueError("Delivery must be consistent within a composite order")
    lines = sales.merge(customers, on="CustomerID", how="left", validate="many_to_one", indicator=True)
    if (lines["_merge"] != "both").any():
        raise ValueError("Unknown customer ID")
    lines = lines.drop(columns="_merge")
    lines = lines.merge(coupons[["Month", "Product_Category", "Discount_pct"]],
                        left_on=["month_name", "Product_Category"],
                        right_on=["Month", "Product_Category"], how="left", validate="many_to_one")
    lines = lines.merge(tax[["Product_Category", "GST"]], on="Product_Category",
                        how="left", validate="many_to_one")
    if lines["GST"].isna().any():
        raise ValueError("Missing GST for a product category")
    # The source has coupon status but no redeemed coupon code. Use the
    # month/category rate only for Used rows as a documented approximation.
    used = lines["Coupon_Status"].eq("Used")
    # Unmatched rates are unknown; zero is a conservative placeholder for discount.
    lines["unknown_discount"] = used & lines["Discount_pct"].isna()
    lines["discount_rate"] = np.where(used, lines["Discount_pct"].fillna(0) / 100, 0)
    if ((lines["Quantity"] <= 0) | (lines["Avg_Price"] < 0) |
        (lines["Delivery_Charges"] < 0) | (lines["GST"] < 0) |
        (lines["discount_rate"] < 0) | (lines["discount_rate"] > 1)).any():
        raise ValueError("Invalid quantity, price, delivery, tax or discount")
    lines["gross"] = lines["Quantity"] * lines["Avg_Price"]
    lines["discount"] = lines["gross"] * lines["discount_rate"]
    lines["net_merchandise"] = lines["gross"] - lines["discount"]
    lines["tax"] = lines["net_merchandise"] * lines["GST"]
    lines["delivery"] = np.where(lines["order_key"].duplicated(), 0, lines["Delivery_Charges"])
    lines["revenue"] = lines["net_merchandise"] + lines["delivery"]
    lines["invoice"] = lines["revenue"] + lines["tax"]
    return lines


def load_spend(directory):
    """Load daily marketing spend separately to avoid multiplying it by lines."""
    spend = _read(Path(directory), "Marketing_Spend")
    spend["date"] = pd.to_datetime(spend["Date"], errors="raise")
    spend["spend"] = spend["Offline_Spend"] + spend["Online_Spend"]
    return spend[["date", "spend"]].groupby("date", as_index=False).sum()

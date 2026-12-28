"""Generate fictional input tables for a reproducible public demo."""
from pathlib import Path
import numpy as np
import pandas as pd


def generate(directory):
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    categories = ["Apparel", "Bags", "Office", "Drinkware"]
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    customers = pd.DataFrame({"CustomerID": range(1, 401), "Gender": "Unspecified",
                              "Location": rng.choice(["North", "South", "West"], 400),
                              "Tenure_Months": rng.integers(1, 25, 400)})
    rows = []
    for order in range(2200):
        customer = int(rng.integers(1, 401))
        date = pd.Timestamp("2019-01-01") + pd.Timedelta(days=int(rng.integers(0, 365)))
        delivery = float(rng.choice([0, 3, 5]))
        for _ in range(int(rng.integers(1, 4))):
            category = str(rng.choice(categories)
            )
            sku = category + "-" + str(rng.integers(1, 5))
            rows.append([customer, order, int(date.strftime("%Y%m%d")), sku, sku,
                         category, int(rng.integers(1, 5)), round(float(rng.uniform(5, 60)), 2),
                         delivery, str(rng.choice(["Used", "Clicked", "Not Used"]))])
    sales = pd.DataFrame(rows, columns=["CustomerID", "Transaction_ID", "Transaction_Date",
        "Product_SKU", "Product_Description", "Product_Category", "Quantity", "Avg_Price",
        "Delivery_Charges", "Coupon_Status"])
    coupons = pd.DataFrame([(m, c, "DEMO", 10) for m in months for c in categories],
                           columns=["Month", "Product_Category", "Coupon_Code", "Discount_pct"])
    tax = pd.DataFrame({"Product_Category": categories, "GST": [0.1, 0.12, 0.05, 0.08]})
    spend = pd.DataFrame({"Date": pd.date_range("2019-01-01", periods=365),
                          "Offline_Spend": rng.integers(10, 80, 365),
                          "Online_Spend": rng.integers(20, 120, 365)})
    sales.to_csv(folder / "Online_Sales.csv", index=False)
    customers.to_excel(folder / "CustomersData.xlsx", index=False)
    coupons.to_csv(folder / "Discount_Coupon.csv", index=False)
    tax.to_excel(folder / "Tax_amount.xlsx", index=False)
    spend.to_csv(folder / "Marketing_Spend.csv", index=False)

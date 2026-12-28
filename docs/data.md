# Input tables

Place exactly one CSV or XLSX for each stem in the local data directory. Column headers are trimmed.

| Stem | Required columns |
|---|---|
| Online_Sales | CustomerID, Transaction_ID, Transaction_Date (YYYYMMDD), Product_SKU, Product_Category, Quantity, Avg_Price, Delivery_Charges, Coupon_Status |
| CustomersData | CustomerID, Location |
| Discount_Coupon | Month (Jan through Dec), Product_Category, Discount_pct (0–100) |
| Tax_amount | Product_Category, GST (decimal fraction) |
| Marketing_Spend | Date, Offline_Spend, Online_Spend |

Customer IDs must be unique in the customer table. Coupon month/category and tax category must be unique. Within a composite order (customer, date, transaction ID), delivery must be consistent. The source uses month names without a year, so multi-year coupon schedules need an additional year key before use.

Only Used rows receive the matched coupon rate. Missing rates on Used rows are flagged and treated as zero for an explicitly incomplete estimate. Confirm actual redemption and shipping allocation with the source owner before financial reporting. Marketing spend stays at daily grain and is never summed after joining it to sales lines.

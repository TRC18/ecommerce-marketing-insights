# Interview study guide

## 1. Explain the business problem

The retailer wants to understand purchasing behavior, allocate marketing effort and identify useful customer groups. Begin with a reliable transaction table, then summarize behavior and test predictive ideas. The public demo uses fictional data.

## 2. Follow the code

### Input and invoice calculation — marketing/data.py

- `_read` accepts one CSV or XLSX per source and trims column names.
- `load_lines` parses dates, builds an order key from customer, date and transaction ID, and validates many-to-one joins. A many-to-many join can inflate revenue.
- Gross merchandise is quantity times average price. Discount is gross times the discount rate. Tax is applied to discounted merchandise. Revenue here includes delivery and excludes tax. Invoice is revenue plus tax.
- The source repeats delivery across order lines. The code assigns it to the first line only. Used coupons are matched by month and category because a redeemed code is unavailable. Unknown rates are flagged and treated as zero.
- `load_spend` keeps marketing spend at daily grain. Joining it to every sales line and summing would multiply spend.

### Descriptive analysis — marketing/analysis.py

- `monthly_kpis` uses distinct orders and customers. AOV is revenue divided by distinct orders. New customers first appear in the observed month. Existing customers appeared earlier.
- `breakdowns` repeats the aggregation by month, week, date, weekday, category and location. Category counts can overlap when an order spans categories.
- `marketing_comparison` aligns daily spend and revenue. Correlation can reflect seasonality or reverse causality. A randomized experiment or credible causal design is needed to estimate incremental impact.
- `cohort_retention` assigns each customer to their first observed purchase month. Each cell divides active customers at a given age by the initial cohort size. Blank cells represent unobserved or absent activity and should be checked against the observation window.
- `basket_rules` counts distinct SKUs in each order. Support is the fraction of orders containing both products. Confidence is P(B|A). Lift is confidence divided by P(B). Lift above one suggests positive association. Low support can make a rule unstable.

### Segmentation — marketing/analysis.py

- `customer_features` computes recency, frequency and monetary value using only dates at or before the cutoff.
- `rfm_segments` ranks customers into relative scores from one to three. Lower recency receives a higher score. The sum maps to Standard, Silver, Gold or Premium. Ties can change group sizes.
- `cluster_customers` log-transforms RFM, standardizes features and runs K-Means. Cluster numbers are arbitrary. Inspect profiles before assigning names. Select k using stability, silhouette and business usefulness.
- Example actions include loyalty recognition for high-value active customers, relevant recommendations for engaged customers and controlled win-back experiments for inactive customers. Measure incremental margin and avoid blanket discounts.

### Prediction — marketing/models.py

- `evaluate_snapshot` builds features from history and labels from later purchases. Future spend is summed over 90 days. Training-customer quantiles define Low, Medium and High bands. These bands are a value proxy, not lifetime profit.
- For next purchase, the label is days from cutoff until the next observed order. Customers with no later order are excluded. This creates selection bias and right censoring. A survival model can handle censoring more directly.
- `_evaluate` fits an imputer, scaler and class-weighted logistic regression on training customers. A most-frequent dummy model provides a baseline. Balanced accuracy averages recall across observed classes. Review per-class precision and recall alongside it.
- The split holds out customers at one snapshot. It cannot establish performance across future periods. Use rolling time validation, compare against simple baselines and verify feature availability before deployment.

### Running and testing

- `main.py` connects loading, analysis and evaluation and saves aggregate outputs.
- `marketing/demo.py` generates deterministic fictional inputs. It is safe to use for demonstrations.
- `marketing/plots.py` renders a monthly comparison chart.
- `tests/test_analysis.py` checks invoice reconciliation, distinct orders, snapshot isolation and basket metric bounds.

## 3. Practice interview questions

**Why did you count distinct orders?** One order can have several item lines. Row counts overstate orders and distort AOV.

**Why not sum marketing spend after the sales join?** A daily amount would be repeated for every line. Aggregate both sources to a common time grain first.

**Is this true customer lifetime value?** No. The implemented target is future 90-day revenue. True CLV usually needs a longer horizon, margin, retention and discounting assumptions.

**What is data leakage here?** Features computed after the prediction cutoff, or thresholds derived from test outcomes, can make evaluation optimistic. The pipeline uses historical features and training-only thresholds.

**How would you choose a cross-sell offer?** Filter by adequate support, inspect lift and margin, then test the recommendation experimentally.

**How do you compare cohorts fairly?** Compare the same months since acquisition and account for incomplete follow-up and first-observed-purchase limitations.

**What would you improve next?** Verify coupon attribution and delivery semantics, add rolling snapshots, test class stability and evaluate incremental business outcomes.

## 4. Original notebook context

The earlier notebook explored similar questions in a long sequential workflow. This version separates reusable functions, counts orders at composite grain, keeps spend separate and uses time-separated features and labels. Original cell outputs and customer data are deliberately excluded from the public repository.

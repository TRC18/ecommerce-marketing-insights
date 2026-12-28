# E-commerce marketing insights

A reproducible Python capstone covering transaction economics, customer segmentation, basket analysis and customer purchase prediction. The project rebuilds an earlier exploratory notebook into tested modules with a fictional public demo.

![Monthly revenue and marketing spend on fictional data](docs/images/monthly-demo.svg)

*Illustration uses generated fictional data. Revenue excludes tax and includes delivery. Spend and revenue moving together does not establish causal lift.*

## Run the demo

Python 3.11+ is recommended. From the repository root on Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python main.py --demo
```

The demo generates fictional inputs and writes aggregate results to `artifacts/`. It runs without the original customer data.

## Business questions

| Question | Approach | Output |
|---|---|---|
| How are sales changing? | Distinct orders, revenue, AOV and quantity by time, category and location | `monthly_kpis.csv`, `by_*.csv` |
| How do discounts and costs affect invoices? | Gross, discount, tax and delivery reconciliation | Monthly KPI table |
| How do new and returning customers differ? | First observed purchase month and subsequent activity | New/existing revenue and customer counts |
| Which products sell together? | Pairwise support, confidence and lift by order | `basket_rules.csv` |
| Which customers should be retained? | RFM scoring and standardized K-Means | `rfm_profile.csv`, `cluster_profile.csv` |
| Can future spend or purchase timing be predicted? | Snapshot features, logistic regression and a dummy baseline | `classification.json` |
| Which cohorts retain best? | Monthly acquisition cohorts and activity by months since first purchase | `cohort_retention.csv` |

## Use authorized local data

Place the five source tables in `data/` using the filenames in [the input guide](docs/data.md). Then run

```powershell
python main.py --data data --cutoff 2019-06-30
```

Choose a cutoff with at least 90 days of subsequent observation. The default matches the original study period. Outputs are written locally to `artifacts/`. The original datasets and notebook are excluded from this repository.

## Project layout

- `marketing/data.py` — input validation, joins and invoice calculations
- `marketing/analysis.py` — KPIs, cohorts, RFM, clustering and basket rules
- `marketing/models.py` — snapshot classification and baseline evaluation
- `marketing/demo.py` — deterministic fictional data generator
- `marketing/plots.py` — aggregate chart rendering
- `main.py` — command-line entry point
- `tests/` — synthetic-data tests
- `notebooks/learning_walkthrough.ipynb` — guided explanation
- [Interview guide](docs/interview_guide.md) — concepts, code walkthrough and limitations

## Important assumptions

The source has coupon status but no redeemed coupon code. A month/category rate is used only for rows marked Used. Unmatched used coupons receive a zero placeholder and are counted in the console warning. This is an estimate, not verified discount attribution. Delivery is assumed to be repeated on each line of an order and is charged once per composite order. Tax is a decimal rate applied to discounted merchandise.

Customer IDs and dates are part of the order key because transaction IDs can repeat across customers. Customer acquisition means first observed purchase in the available window. Category order counts are not additive across categories.

The spend classifier predicts a 90-day revenue band, a proxy for future value rather than full lifetime value or profit. The next-purchase model covers only customers with a subsequently observed purchase, so its estimates are conditional and subject to censoring. Evaluation holds out customers at one snapshot; validate across later time windows before deployment. Marketing correlations are descriptive and do not establish causality.

## Data use

Use only authorized source data. Do not commit customer records or local outputs. The included demo is fictional. No rights to redistribute the original dataset are asserted.

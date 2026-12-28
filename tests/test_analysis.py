import pandas as pd
import pytest

from marketing.analysis import basket_rules, cohort_retention, customer_features, monthly_kpis
from marketing.data import load_lines, load_spend
from marketing.demo import generate


@pytest.fixture
def source(tmp_path):
    generate(tmp_path)
    return tmp_path


def test_loading_and_order_grain(source):
    x = load_lines(source)
    assert x["order_key"].nunique() == 2200
    assert (x["invoice"] - x["revenue"] - x["tax"]).abs().max() < 1e-8
    assert x["delivery"].sum() == pytest.approx(x.groupby("order_key")["Delivery_Charges"].first().sum())
    kpis = monthly_kpis(x, load_spend(source))
    assert kpis["orders"].sum() == 2200
    assert kpis["revenue"].sum() == pytest.approx(x["revenue"].sum())


def test_snapshot_and_cohorts(source):
    x = load_lines(source)
    f = customer_features(x, "2019-06-30")
    past = customer_features(x[x["date"] <= "2019-06-30"], "2019-06-30")
    pd.testing.assert_frame_equal(f, past)
    retention = cohort_retention(x)
    assert (retention[0] == 1).all()
    assert (retention.fillna(0) <= 1).all().all()


def test_basket_rules(source):
    rules = basket_rules(load_lines(source))
    assert rules["support"].between(0, 1).all()
    assert rules["confidence"].between(0, 1).all()

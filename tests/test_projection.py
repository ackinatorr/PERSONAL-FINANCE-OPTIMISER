"""Tests for the TVM wealth projection engine."""

import pytest

from models.projection import (
    future_value_balance,
    future_value_annuity,
    calculate_projected_wealth,
    calculate_projection_series,
    calculate_per_asset_projections,
)


# ── Low-level TVM formulas ──────────────────────────────────────────────────
def test_future_value_balance_compounds():
    # $1000 at 12% annual (1% monthly) for 12 months = 1000 * (1.01)^12
    assert future_value_balance(1000.0, 0.01, 12) == pytest.approx(1000 * (1.01) ** 12)


def test_future_value_balance_zero_rate_is_flat():
    assert future_value_balance(5000.0, 0.0, 24) == 5000.0


def test_future_value_annuity_positive_rate():
    # $100/mo at 1% monthly for 12 months
    r = 0.01
    expected = 100 * (((1 + r) ** 12 - 1) / r)
    assert future_value_annuity(100.0, r, 12) == pytest.approx(expected)


def test_future_value_annuity_zero_rate_is_linear():
    assert future_value_annuity(100.0, 0.0, 12) == 100.0 * 12


def test_future_value_annuity_zero_amount():
    assert future_value_annuity(0.0, 0.05, 12) == 0.0


# ── Projected wealth ────────────────────────────────────────────────────────
def test_projected_wealth_grows_with_savings(aggressive_saver):
    from utils.optimizer import run_optimization

    res = run_optimization(aggressive_saver)
    # Starting net worth: 45000 + 10000 = 55000
    assert res.projection_series[0] == pytest.approx(55000.0)
    # After 12 months the net worth must be strictly higher than today
    assert res.net_worth_projection_12m > 55000.0


def test_projected_wealth_with_no_allocation_is_pure_compound():
    from models.engine import OptimizationResult

    fake = OptimizationResult(
        user_name="x",
        risk_constraint="moderate",
        total_income=1000.0,
        total_expenses=500.0,
        monthly_surplus=500.0,
        total_assets=1000.0,
        total_liabilities=0.0,
    )
    # assets: savings 1000 at 4% annual → 0.04/12 monthly
    # optimization budget exists but no allocation is drawn here, so annual growth
    # with zero monthly additions is just the compound base.
    from models.profile import UserProfile, Goal
    from datetime import date

    user = UserProfile(
        name="x",
        income={"salary": 1000.0},
        expenses={"living": 500.0},
        assets={"savings": 1000.0},
        liabilities={},
        interest_rates={},
        expected_returns={"savings": 0.04},
        goals={},
        risk_constraint="moderate",
    )
    nw = calculate_projected_wealth(user, fake, months=12)
    # calculate_projected_wealth rounds to 2dp
    assert nw == pytest.approx(1000 * (1 + 0.04 / 12) ** 12, abs=0.01)


def test_series_is_monotonic_for_saver(aggressive_saver):
    from utils.optimizer import run_optimization

    res = run_optimization(aggressive_saver)
    series = res.projection_series
    assert set(series.keys()) == set(range(0, 13))
    vals = [series[k] for k in sorted(series)]
    assert vals == sorted(vals)  # monotonic non-decreasing


def test_per_asset_projections_shape(aggressive_saver):
    from utils.optimizer import run_optimization

    res = run_optimization(aggressive_saver)
    per = res.per_asset_projections
    assert set(per.keys()) == {"index_funds", "savings"}
    # Each projected balance exceeds its current starting balance (positive growth)
    assert per["index_funds"] > 45000.0
    assert per["savings"] > 10000.0
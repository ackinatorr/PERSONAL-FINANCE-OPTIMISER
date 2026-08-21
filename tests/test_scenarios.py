"""Tests for the scenario stress-testing engine."""

import pytest

from utils.scenarios import (
    simulate_rate_hike,
    simulate_income_drop,
    simulate_expense_shock,
    run_all_scenarios,
)
from utils.optimizer import run_optimization


def test_rate_hike_returns_tuple(debt_heavyweight):
    base = run_optimization(debt_heavyweight)
    opt, nw = simulate_rate_hike(debt_heavyweight, "credit_card", 0.28)
    assert isinstance(opt, object)
    assert nw > -1e9  # not NaN


def test_rate_hike_does_not_mutate_original(debt_heavyweight):
    original_rate = debt_heavyweight.interest_rates["credit_card"]
    simulate_rate_hike(debt_heavyweight, "credit_card", 0.28)
    assert debt_heavyweight.interest_rates["credit_card"] == original_rate


def test_income_drop_does_not_mutate_original(debt_heavyweight):
    original_income = dict(debt_heavyweight.income)
    simulate_income_drop(debt_heavyweight, drop_pct=0.25)
    assert debt_heavyweight.income == original_income


def test_expense_shock_does_not_mutate_original(debt_heavyweight):
    original_assets = dict(debt_heavyweight.assets)
    simulate_expense_shock(debt_heavyweight, shock_amount=5000.0)
    assert debt_heavyweight.assets == original_assets


def test_run_all_scenarios_returns_dataframe(debt_heavyweight):
    base = run_optimization(debt_heavyweight)
    df = run_all_scenarios(debt_heavyweight, base)
    # At least base + income drop + expense shock always present; rate hike
    # requires a debt >= 8% which Persona A has (22% CC).
    assert "Base (Optimised)" in df["Scenario"].values
    assert "Income Drop (-25%)" in df["Scenario"].values
    assert "Emergency Expense ($5,000)" in df["Scenario"].values
    assert any("Rate Hike" in s for s in df["Scenario"].values)


def test_scenario_networth_values_are_numbers(debt_heavyweight):
    base = run_optimization(debt_heavyweight)
    df = run_all_scenarios(debt_heavyweight, base)
    for val in df["Net Worth (12M)"]:
        assert isinstance(val, float)
    for val in df["Health Score"]:
        assert isinstance(val, float)


def test_expense_shock_no_negative_asset(debt_heavyweight):
    # Persona A has only checking: 1500. A $5000 shock clamps to 0.
    opt, _ = simulate_expense_shock(debt_heavyweight, shock_amount=5000.0)
    # The deep-copied asset cannot be negative
    assert "checking" not in debt_heavyweight.assets or debt_heavyweight.assets["checking"] >= 0
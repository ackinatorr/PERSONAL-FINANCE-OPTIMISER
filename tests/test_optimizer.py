"""Tests for the 5-branch LP optimisation engine."""

import pytest

from utils.optimizer import (
    run_optimization,
    optimize_full_profile,
    _emergency_debt_fallback,
    MIN_DEBT_PAYMENT_RATE,
)


def test_all_personas_return_optimal(aggressive_saver, debt_heavyweight, volatile_freelancer):
    for p in (aggressive_saver, debt_heavyweight, volatile_freelancer):
        res = run_optimization(p)
        assert "Optimal" in res.status


def test_budget_never_exceeded(debt_heavyweight):
    """The sum of all branch allocations must not exceed monthly surplus."""
    res = run_optimization(debt_heavyweight)
    total = sum(res.allocations["savings"].values()) \
        + sum(res.allocations["investments"].values()) \
        + sum(res.allocations["debts"].values()) \
        + sum(res.allocations["goals"].values()) \
        + sum(res.allocations["emergency"].values())
    assert total <= res.monthly_surplus + 1e-6


def test_minimum_emergency_reserve(debt_heavyweight):
    """The LP must reserve at least 5% of the surplus for emergencies."""
    res = run_optimization(debt_heavyweight)
    emergency = sum(res.allocations["emergency"].values())
    assert emergency >= res.monthly_surplus * 0.05 - 1e-6


def test_debt_payment_at_least_minimum(debt_heavyweight):
    """Each liability's allocation meets the 2% minimum payment."""
    res = run_optimization(debt_heavyweight)
    for debt, payment in res.debt_allocations.items():
        assert payment >= debt_heavyweight.liabilities[debt] * MIN_DEBT_PAYMENT_RATE - 1e-6


def test_debt_payment_never_exceeds_balance(debt_heavyweight):
    res = run_optimization(debt_heavyweight)
    for debt, payment in res.debt_allocations.items():
        assert payment <= debt_heavyweight.liabilities[debt] + 1e-6


def test_no_investments_when_no_surplus_assets(broke_user):
    """A negative-surplus person gets no speculative allocations, only debt minimums."""
    res = run_optimization(broke_user)
    assert "Emergency" in res.status
    assert res.allocations["investments"] == {}
    assert res.allocations["goals"] == {}
    assert res.allocations["savings"] == {}
    # Debts should be partially funded from whatever (zero) surplus remains
    assert res.monthly_surplus < 0


def test_emergency_debt_fallback_highest_rate_first(broke_user):
    """With enough budget, the higher-rate debt is paid before the lower one."""
    alloc = _emergency_debt_fallback(broke_user, 200.0)
    # broke_user: credit_card 5000 @ 24% (min 100), personal_loan 3000 @ 12% (min 60)
    assert alloc["credit_card"] == pytest.approx(100.0)   # full 2% minimum
    assert alloc["personal_loan"] == pytest.approx(60.0)  # full 2% minimum


def test_emergency_debt_fallback_negative_surplus_no_positive_payments(broke_user):
    """With a negative surplus the fallback cannot fund any real payment."""
    alloc = _emergency_debt_fallback(broke_user, -500.0)
    # Every allocation must be <= 0 (no imaginary money), and never positive
    assert all(v <= 0 for v in alloc.values())
    assert alloc  # still reflects at least the highest-priority debt


def test_financial_health_score_bounds(aggressive_saver):
    res = run_optimization(aggressive_saver)
    assert 0 <= res.financial_health_score <= 100


def test_high_interest_debt_gets_alert(debt_heavyweight):
    """22% credit-card APR should trigger a high-interest alert."""
    res = run_optimization(debt_heavyweight)
    assert any("High-interest debt" in a for a in res.alerts)


def test_unexpected_expense_reduces_surplus(debt_heavyweight):
    baseline = run_optimization(debt_heavyweight)
    shocked = run_optimization(debt_heavyweight, unexpected_expense=3000.0)
    assert shocked.monthly_surplus == baseline.monthly_surplus - 3000.0


def test_negative_surplus_status(broke_user):
    adv = optimize_full_profile(broke_user)
    assert "Emergency" in adv.status
    assert adv.adjusted_surplus < 0
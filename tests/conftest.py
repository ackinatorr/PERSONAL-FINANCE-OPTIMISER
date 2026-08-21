"""Shared fixtures for the Personal Finance Optimiser test suite."""

import sys
from pathlib import Path

import pytest

# Ensure project root is importable (repo is not installed, no egg-link).
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models.profile import UserProfile, Goal  # noqa: E402
from datetime import date  # noqa: E402


@pytest.fixture
def debt_heavyweight() -> UserProfile:
    """Persona A — high-interest credit-card debt + car loan."""
    return UserProfile(
        name="Persona A - Debt Heavyweight",
        income={"salary": 7000.0},
        expenses={"fixed": 3000.0, "variable": 1000.0},
        assets={"checking": 1500.0},
        liabilities={"credit_card": 12000.0, "car_loan": 25000.0},
        interest_rates={"credit_card": 0.22, "car_loan": 0.07},
        expected_returns={"checking": 0.01},
        goals={"payoff_debt": Goal(target_amount=37000.0, deadline=date(2028, 1, 1))},
        risk_constraint="conservative",
    )


@pytest.fixture
def volatile_freelancer() -> UserProfile:
    """Persona B — moderate risk with crypto exposure."""
    return UserProfile(
        name="Persona B - Volatile Freelancer",
        income={"base": 2000.0, "freelance_avg": 3500.0},
        expenses={"fixed": 2500.0, "variable": 1500.0},
        assets={"savings": 8000.0, "crypto": 2000.0},
        liabilities={"personal_loan": 4000.0},
        interest_rates={"personal_loan": 0.10},
        expected_returns={"savings": 0.04, "crypto": 0.15},
        goals={"emergency_fund": Goal(target_amount=15000.0, deadline=date(2027, 6, 1))},
        risk_constraint="moderate",
    )


@pytest.fixture
def aggressive_saver() -> UserProfile:
    """Aarav — no liabilities, heavy index-fund investor."""
    return UserProfile(
        name="Aarav - Aggressive Saver",
        income={"salary": 9000.0},
        expenses={"fixed": 2000.0, "variable": 800.0},
        assets={"index_funds": 45000.0, "savings": 10000.0},
        liabilities={},
        interest_rates={},
        expected_returns={"index_funds": 0.08, "savings": 0.04},
        goals={"house_downpayment": Goal(target_amount=100000.0, deadline=date(2030, 12, 31))},
        risk_constraint="aggressive",
    )


@pytest.fixture
def broke_user() -> UserProfile:
    """A persona whose expenses exceed income (negative cashflow)."""
    return UserProfile(
        name="Broke",
        income={"salary": 2000.0},
        expenses={"living": 3000.0},
        assets={"checking": 100.0},
        liabilities={"credit_card": 5000.0, "personal_loan": 3000.0},
        interest_rates={"credit_card": 0.24, "personal_loan": 0.12},
        expected_returns={"checking": 0.0},
        goals={},
        risk_constraint="conservative",
    )
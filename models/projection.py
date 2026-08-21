"""
models/projection.py
====================

1-Year Wealth Projection Engine using Time-Value-of-Money (TVM) formulas.

Formulas Applied:
-----------------
  Future Value of Current Balance (compound interest):
      FV_base = P * (1 + r/12)^months

  Future Value of Monthly Allocations (annuity — money added each month):
      FV_annuity = A * ((1 + r/12)^months - 1) / (r/12)    if r > 0
                 = A * months                                 if r == 0

  Total Projected Assets:
      FV_assets = sum over all assets of (FV_base + FV_annuity)

  Total Projected Liabilities (debt grows with interest, shrinks with payments):
      FV_debt = max(0, Balance * (1 + r/12)^months - Payment * ((...) / (r/12)))

  Net Worth Projection:
      NW = FV_assets - FV_liabilities
"""

from typing import TYPE_CHECKING, Dict, Optional
if TYPE_CHECKING:
    from models.profile import UserProfile
    from models.engine import OptimizationResult


def future_value_balance(principal: float, monthly_rate: float, months: int) -> float:
    """Compound growth of an existing balance."""
    return principal * ((1 + monthly_rate) ** months)


def future_value_annuity(monthly_addition: float, monthly_rate: float, months: int) -> float:
    """Future value of equal monthly contributions (ordinary annuity)."""
    if monthly_rate > 0:
        return monthly_addition * (((1 + monthly_rate) ** months - 1) / monthly_rate)
    return monthly_addition * months


def calculate_projected_wealth(
    user: "UserProfile",
    opt_result: "OptimizationResult",
    months: int = 12,
) -> float:
    """
    Calculates projected net worth after `months` months of following
    the LP-optimised allocation.

    Returns: projected_net_worth (float)
    """
    total_assets      = 0.0
    total_liabilities = 0.0

    # ── Asset Growth ─────────────────────────────────────────────────────────
    for asset, balance in user.assets.items():
        rate         = user.expected_returns.get(asset, 0.0)
        monthly_rate = rate / 12
        monthly_add  = opt_result.asset_allocations.get(asset, 0.0)

        fv_base      = future_value_balance(balance, monthly_rate, months)
        fv_annuity   = future_value_annuity(monthly_add, monthly_rate, months)

        total_assets += fv_base + fv_annuity

    # ── Debt Reduction ───────────────────────────────────────────────────────
    for debt, balance in user.liabilities.items():
        rate         = user.interest_rates.get(debt, 0.0)
        monthly_rate = rate / 12
        monthly_pay  = opt_result.debt_allocations.get(debt, 0.0)

        fv_debt      = future_value_balance(balance, monthly_rate, months)
        fv_payments  = future_value_annuity(monthly_pay, monthly_rate, months)

        total_liabilities += max(0.0, fv_debt - fv_payments)

    return round(total_assets - total_liabilities, 2)


def calculate_projection_series(
    user: "UserProfile",
    opt_result: "OptimizationResult",
    months: int = 12,
) -> Dict[int, float]:
    """
    Returns a month-by-month net worth projection dict:
        {0: current_net_worth, 1: NW_month1, ..., 12: NW_month12}
    Useful for charting wealth trajectory curves.
    """
    series: Dict[int, float] = {}

    # Month 0: current net worth
    series[0] = round(
        sum(user.assets.values()) - sum(user.liabilities.values()), 2
    )

    for m in range(1, months + 1):
        series[m] = calculate_projected_wealth(user, opt_result, months=m)

    return series


def calculate_per_asset_projections(
    user: "UserProfile",
    opt_result: "OptimizationResult",
    months: int = 12,
) -> Dict[str, float]:
    """
    Returns projected balance for each individual asset after `months`.
    Useful for breakdown charts.
    """
    breakdown: Dict[str, float] = {}

    for asset, balance in user.assets.items():
        rate         = user.expected_returns.get(asset, 0.0)
        monthly_rate = rate / 12
        monthly_add  = opt_result.asset_allocations.get(asset, 0.0)

        fv_base    = future_value_balance(balance, monthly_rate, months)
        fv_annuity = future_value_annuity(monthly_add, monthly_rate, months)

        breakdown[asset] = round(fv_base + fv_annuity, 2)

    return breakdown

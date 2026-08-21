"""
LP Optimization Engine — 5-Branch Unified Solver
=================================================

Mathematical Framework (Linear Programming):
----------------------------------------------
Monthly Surplus:
    S = sum(Income) - sum(Expenses) - unexpected_expense

Decision Variables Across 5 Financing Branches:
    1. Investments (x_i)       : allocations to assets with expected return r_i (>= 0)
    2. Debts (y_j)             : allocations to liabilities with interest c_j (>= 0.02 * L_j)
    3. Goals (g_k)             : allocations to short/long-term targets with priority weight (1.2x)
    4. Emergency Reserve (e)   : allocation to liquid safety floor (>= 0.05 * S)
    5. Savings (s_m)           : allocations to baseline cash savings accounts (>= 0)

Objective — Maximize total yield Z:
    Z = sum(x_i * r_i)         <- investment return
      + sum(y_j * c_j)         <- interest avoided (yield from debt payoff)
      + sum(g_k * 1.2)         <- priority premium for target goals
      + sum(s_m * 0.01)        <- baseline savings yield
      + e * 0.005              <- reserve stability yield

Constraints:
    1. sum(x_i) + sum(y_j) + sum(g_k) + e + sum(s_m) <= S   (cannot exceed surplus)
    2. y_j >= 0.02 * L_j  for all j                         (minimum 2% debt payment)
    3. y_j <= L_j          for all j                         (cannot overpay a debt)
    4. e >= 0.05 * S                                         (at least 5% reserved for emergency)
    5. x_i, g_k, s_m >= 0                                    (non-negative allocations)
"""

from typing import List, Optional, Dict
from pulp import (
    LpProblem, LpMaximize, LpVariable, LpStatus,
    lpSum, value, PULP_CBC_CMD
)
from models.profile import UserProfile
from models.engine import OptimizationResult, AdvancedOptimizationResult
from models.projection import (
    calculate_projected_wealth,
    calculate_projection_series,
    calculate_per_asset_projections,
)

# ── Constants ────────────────────────────────────────────────────────────────
EMERGENCY_MONTHS = {"conservative": 6, "moderate": 4, "aggressive": 2}
MIN_DEBT_PAYMENT_RATE = 0.02   # 2% of liability balance minimum per month


def optimize_full_profile(user: UserProfile, unexpected_expense: float = 0.0) -> AdvancedOptimizationResult:
    """
    Unified 5-Branch LP Engine:
    Solves for savings, investments, debt repayment, emergency reserves, and long-term goals.
    """
    total_income = sum(user.income.values())
    total_expenses = sum(user.expenses.values())
    surplus = total_income - total_expenses - unexpected_expense

    debt_names = list(user.liabilities.keys())
    min_payments = {d: user.liabilities[d] * MIN_DEBT_PAYMENT_RATE for d in debt_names}

    if surplus <= 0:
        emergency_debt_alloc = {}
        rem = max(0.0, surplus)
        sorted_debts = sorted(user.interest_rates.items(), key=lambda item: item[1], reverse=True)
        for debt, rate in sorted_debts:
            mp = min_payments.get(debt, 0.0)
            if rem >= mp:
                emergency_debt_alloc[debt] = round(mp, 2)
                rem -= mp
            else:
                emergency_debt_alloc[debt] = round(rem, 2)
                rem = 0.0
                break

        return AdvancedOptimizationResult(
            user_name=user.name,
            adjusted_surplus=surplus,
            allocations={
                "savings": {},
                "investments": {},
                "debts": emergency_debt_alloc,
                "emergency": {},
                "goals": {}
            },
            status="🚨 Emergency: Negative Cashflow"
        )

    prob = LpProblem(f"Full_Optimization_{user.name.replace(' ', '_')}", LpMaximize)

    # 1. Define Decision Variables for all 5 Branches
    invest_names = list(user.expected_returns.keys())
    invest_vars = {a: LpVariable(f"inv_{a}", lowBound=0) for a in invest_names}

    saving_names = [a for a in user.assets.keys() if a not in user.expected_returns or user.expected_returns[a] == 0]
    save_vars = {s: LpVariable(f"save_{s}", lowBound=0) for s in saving_names}

    debt_vars = {d: LpVariable(f"debt_{d}", lowBound=min_payments[d], upBound=user.liabilities[d]) for d in debt_names}

    goal_names = list(user.goals.keys())
    goal_vars = {g: LpVariable(f"goal_{g}", lowBound=0) for g in goal_names}

    emer_var = LpVariable("emergency_reserve", lowBound=0)

    # 2. Budget & Minimum Allocation Constraints
    prob += (
        lpSum(invest_vars.values()) +
        lpSum(save_vars.values()) +
        lpSum(debt_vars.values()) +
        lpSum(goal_vars.values()) +
        emer_var <= surplus,
        "Max_Surplus"
    )

    # Minimum Emergency Reserve Constraint (5% of surplus)
    prob += emer_var >= (surplus * 0.05), "Min_Emergency"

    # 3. Objective Function
    invest_yield = lpSum([invest_vars[a] * user.expected_returns[a] for a in invest_names])
    debt_yield = lpSum([debt_vars[d] * user.interest_rates.get(d, 0.0) for d in debt_names])
    goal_yield = lpSum([goal_vars[g] * 1.2 for g in goal_names])
    save_yield = lpSum([save_vars[s] * 0.01 for s in saving_names])
    emer_yield = emer_var * 0.005

    prob += invest_yield + debt_yield + goal_yield + save_yield + emer_yield, "Objective"

    # 4. Solve LP
    prob.solve(PULP_CBC_CMD(msg=0))
    solve_status = LpStatus[prob.status]

    if solve_status != "Optimal":
        emergency_debt_alloc = {}
        rem = max(0.0, surplus)
        sorted_debts = sorted(user.interest_rates.items(), key=lambda item: item[1], reverse=True)
        for debt, rate in sorted_debts:
            mp = min_payments.get(debt, 0.0)
            if rem >= mp:
                emergency_debt_alloc[debt] = round(mp, 2)
                rem -= mp
            else:
                emergency_debt_alloc[debt] = round(rem, 2)
                rem = 0.0
                break

        return AdvancedOptimizationResult(
            user_name=user.name,
            adjusted_surplus=surplus,
            allocations={
                "savings": {},
                "investments": {},
                "debts": emergency_debt_alloc,
                "emergency": {},
                "goals": {}
            },
            status="🚨 Emergency Mode: Minimum Debts Unmet"
        )

    # 5. Extract 5-Branch Allocations
    allocs = {
        "savings": {s: round(v.varValue, 2) for s, v in save_vars.items() if v.varValue and v.varValue > 0},
        "investments": {a: round(v.varValue, 2) for a, v in invest_vars.items() if v.varValue and v.varValue > 0},
        "debts": {d: round(v.varValue, 2) for d, v in debt_vars.items() if v.varValue and v.varValue > 0},
        "goals": {g: round(v.varValue, 2) for g, v in goal_vars.items() if v.varValue and v.varValue > 0},
        "emergency": {"cash_reserve": round(emer_var.varValue, 2) if emer_var.varValue and emer_var.varValue > 0 else 0.0}
    }

    return AdvancedOptimizationResult(
        user_name=user.name,
        adjusted_surplus=surplus,
        allocations=allocs,
        status="Optimal - Wealth Maximized"
    )

# Alias for algorithm compatibility
optimize_portfolio = optimize_full_profile


def run_optimization(profile: UserProfile, unexpected_expense: float = 0.0) -> OptimizationResult:
    """
    Main optimization entry point:
    Executes the 5-branch unified solver and attaches TVM projections and health scores.
    """
    advanced_res = optimize_full_profile(profile, unexpected_expense=unexpected_expense)
    allocs = advanced_res.allocations
    status_msg = advanced_res.status

    total_income = sum(profile.income.values())
    total_expenses = sum(profile.expenses.values())
    S = advanced_res.adjusted_surplus

    total_assets = sum(profile.assets.values())
    total_liabilities = sum(profile.liabilities.values())
    alerts = []

    # Map nested 5 branches to flat dictionaries for backwards compatibility
    debt_allocations = allocs.get("debts", {})
    asset_allocations = {**allocs.get("investments", {}), **allocs.get("savings", {})}
    goal_allocations = allocs.get("goals", {})
    emergency_fund_contribution = sum(allocs.get("emergency", {}).values())

    # Check emergency gap
    months_needed = EMERGENCY_MONTHS.get(profile.risk_constraint, 4)
    target_emergency = total_expenses * months_needed
    current_liquid = (profile.assets.get("savings", 0) + profile.assets.get("checking", 0))
    emergency_gap = max(0.0, target_emergency - current_liquid)

    if emergency_gap > 0:
        alerts.append(
            f"Emergency fund gap of ${emergency_gap:,.0f}. "
            f"Allocating ${emergency_fund_contribution:,.0f}/mo to reserves."
        )

    # ── 8. Derived Metrics using TVM Projection Engine ───────────────────────
    _partial = OptimizationResult(
        user_name=profile.name,
        risk_constraint=profile.risk_constraint,
        status=status_msg,
        total_income=total_income,
        total_expenses=total_expenses,
        monthly_surplus=S,
        total_assets=total_assets,
        total_liabilities=total_liabilities,
        allocations=allocs,
        emergency_fund_contribution=round(emergency_fund_contribution, 2),
        debt_allocations=debt_allocations,
        asset_allocations=asset_allocations,
        goal_allocations=goal_allocations,
        months_to_debt_free=None,
        net_worth_projection_12m=0.0,
        goal_progress_pct=None,
        debt_to_income_ratio=0.0,
        savings_rate_pct=0.0,
        financial_health_score=0.0,
        alerts=[],
    )

    net_worth_projection = calculate_projected_wealth(profile, _partial, months=12)
    projection_series = calculate_projection_series(profile, _partial, months=12)
    per_asset_proj = calculate_per_asset_projections(profile, _partial, months=12)

    total_debt_payments = sum(debt_allocations.values())
    months_to_debt_free: Optional[float] = None
    if total_liabilities > 0 and total_debt_payments > 0:
        months_to_debt_free = round(total_liabilities / total_debt_payments, 1)

    goal_progress_pct: Optional[float] = None
    if profile.goals:
        primary_goal = list(profile.goals.values())[0]
        total_assets_12m = sum(per_asset_proj.values())
        goal_progress_pct = round(
            min((total_assets_12m / primary_goal.target_amount) * 100, 100), 1
        )

    dti = round((total_liabilities / (total_income * 12)) * 100, 1) if total_income else 0
    total_alloc = sum(asset_allocations.values()) + sum(goal_allocations.values()) + emergency_fund_contribution
    savings_rate = round((total_alloc / total_income) * 100, 1) if total_income else 0

    score = 100.0
    if dti > 36: score -= 20
    if dti > 50: score -= 15
    if emergency_gap > 0: score -= 15
    if savings_rate < 10: score -= 10
    if any(r > 0.15 for r in profile.interest_rates.values()): score -= 20
    if S < 0: score -= 25

    for d, r in profile.interest_rates.items():
        if r > 0.15:
            alerts.append(
                f"High-interest debt '{d}' at {r*100:.0f}% APR flagged. "
                f"Allocated ${debt_allocations.get(d, 0):,.0f}/mo."
            )
    if S < 500:
        alerts.append(f"Low monthly surplus ${S:,.0f}. Review expenses.")

    return OptimizationResult(
        user_name=profile.name,
        risk_constraint=profile.risk_constraint,
        status=status_msg,
        total_income=total_income,
        total_expenses=total_expenses,
        monthly_surplus=S,
        total_assets=total_assets,
        total_liabilities=total_liabilities,
        allocations=allocs,
        emergency_fund_contribution=round(emergency_fund_contribution, 2),
        debt_allocations=debt_allocations,
        asset_allocations=asset_allocations,
        goal_allocations=goal_allocations,
        months_to_debt_free=months_to_debt_free,
        net_worth_projection_12m=net_worth_projection,
        goal_progress_pct=goal_progress_pct,
        projection_series=projection_series,
        per_asset_projections=per_asset_proj,
        debt_to_income_ratio=dti,
        savings_rate_pct=savings_rate,
        financial_health_score=round(max(0.0, score), 1),
        alerts=alerts,
    )


def run_all(profiles: List[UserProfile]) -> List[OptimizationResult]:
    """Runs LP optimization for every persona and returns all results."""
    return [run_optimization(p) for p in profiles]

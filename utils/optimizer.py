"""
LP Optimization Engine
======================

Mathematical Framework (Linear Programming):
----------------------------------------------
Monthly Surplus:
    S = sum(Income) - sum(Expenses)

Decision Variables:
    x_i  = allocation to investable asset i      (>= 0)
    y_j  = allocation to debt repayment j        (>= min_payment_j)

Objective — Maximize total yield Z:
    Z = sum(x_i * r_i)   <- investment return
      + sum(y_j * c_j)   <- interest avoided (yield from debt payoff)

Constraints:
    1. sum(x_i) + sum(y_j) <= S          (cannot exceed monthly surplus)
    2. y_j >= 0.02 * L_j  for all j      (minimum 2% of liability balance)
    3. y_j <= L_j          for all j      (cannot overpay a debt)
    4. x_i >= 0            for all i      (no short-selling)
    5. Emergency fund floor:
       if emergency_gap > 0:
           x_emergency >= emergency_monthly_floor
"""

from typing import List, Optional
from pulp import (
    LpProblem, LpMaximize, LpVariable, LpStatus,
    lpSum, value, PULP_CBC_CMD
)
from models.profile import UserProfile
from models.engine import OptimizationResult
from models.projection import (
    calculate_projected_wealth,
    calculate_projection_series,
    calculate_per_asset_projections,
)

# ── Constants ────────────────────────────────────────────────────────────────
EMERGENCY_MONTHS = {"conservative": 6, "moderate": 4, "aggressive": 2}
MIN_DEBT_PAYMENT_RATE = 0.02   # 2% of liability balance minimum per month


def run_optimization(profile: UserProfile) -> OptimizationResult:
    """
    Solves the LP allocation problem for a single UserProfile.
    Maximizes: Z = sum(x_i * r_i) + sum(y_j * c_j)
    """
    # ── 1. Compute Surplus (S) ───────────────────────────────────────────────
    total_income   = sum(profile.income.values())
    total_expenses = sum(profile.expenses.values())
    S              = total_income - total_expenses       # Monthly Surplus

    total_assets      = sum(profile.assets.values())
    total_liabilities = sum(profile.liabilities.values())
    alerts = []

    # ── 2. Emergency Fund Gap ────────────────────────────────────────────────
    months_needed      = EMERGENCY_MONTHS[profile.risk_constraint]
    target_emergency   = total_expenses * months_needed
    current_liquid     = (profile.assets.get("savings", 0)
                          + profile.assets.get("checking", 0))
    emergency_gap      = max(0.0, target_emergency - current_liquid)

    # Minimum monthly emergency contribution (if gap exists)
    # Aim to close the gap within 12 months, capped at 25% of surplus
    emergency_floor = 0.0
    if emergency_gap > 0:
        emergency_floor = min(emergency_gap / 12, S * 0.25)
        alerts.append(
            f"Emergency fund gap of ${emergency_gap:,.0f}. "
            f"Allocating at least ${emergency_floor:,.0f}/mo."
        )

    # Effective surplus after emergency floor
    S_available = max(0.0, S - emergency_floor)

    # ── 3. Build Investable Assets ───────────────────────────────────────────
    # Exclude pure-cash accounts; only include assets with expected returns
    asset_names   = list(profile.expected_returns.keys())
    asset_returns = {a: profile.expected_returns[a] for a in asset_names}

    # ── 4. Build Debt Variables ──────────────────────────────────────────────
    debt_names      = list(profile.liabilities.keys())
    debt_balances   = {d: profile.liabilities[d]     for d in debt_names}
    debt_rates      = {d: profile.interest_rates.get(d, 0.0) for d in debt_names}
    min_payments    = {d: MIN_DEBT_PAYMENT_RATE * debt_balances[d] for d in debt_names}

    # ── 5. Formulate LP ─────────────────────────────────────────────────────
    prob = LpProblem(f"FinanceOptimiser_{profile.name}", LpMaximize)

    # Decision variables: x_i (investments), y_j (debt payments)
    x = {a: LpVariable(f"x_{a}", lowBound=0) for a in asset_names}
    y = {d: LpVariable(f"y_{d}", lowBound=min_payments[d],
                        upBound=debt_balances[d])
         for d in debt_names}

    # Objective: Maximize Z = sum(x_i * r_i) + sum(y_j * c_j)
    investment_yield = lpSum(x[a] * asset_returns[a] for a in asset_names)
    debt_yield       = lpSum(y[d] * debt_rates[d]    for d in debt_names)
    prob += investment_yield + debt_yield, "Maximize_Total_Yield"

    # Constraint 1: Total allocations <= available surplus
    prob += (
        lpSum(x[a] for a in asset_names) + lpSum(y[d] for d in debt_names)
        <= S_available,
        "Budget_Constraint"
    )

    # Constraint 2 is embedded via lowBound on y_j (y_j >= 0.02 * L_j)
    # Constraint 3 is embedded via upBound  on y_j (y_j <= L_j)

    # ── 6. Solve ─────────────────────────────────────────────────────────────
    prob.solve(PULP_CBC_CMD(msg=0))

    solve_status = LpStatus[prob.status]
    if solve_status != "Optimal":
        alerts.append(f"LP solver status: {solve_status}. Using minimum feasible allocation.")

    # ── 7. Extract Results ───────────────────────────────────────────────────
    asset_allocations = {
        a: round(max(0.0, value(x[a]) or 0.0), 2) for a in asset_names
    }
    debt_allocations = {
        d: round(max(min_payments[d], value(y[d]) or min_payments[d]), 2)
        for d in debt_names
    }

    Z = value(prob.objective) or 0.0

    # ── 8. Derived Metrics using TVM Projection Engine ───────────────────────
    # Build a temporary partial result to pass into projection functions
    _partial = OptimizationResult(
        user_name=profile.name,
        risk_constraint=profile.risk_constraint,
        total_income=total_income,
        total_expenses=total_expenses,
        monthly_surplus=S,
        total_assets=total_assets,
        total_liabilities=total_liabilities,
        emergency_fund_contribution=round(emergency_floor, 2),
        debt_allocations=debt_allocations,
        asset_allocations=asset_allocations,
        months_to_debt_free=None,
        net_worth_projection_12m=0.0,
        goal_progress_pct=None,
        debt_to_income_ratio=0.0,
        savings_rate_pct=0.0,
        financial_health_score=0.0,
        alerts=[],
    )

    # TVM-accurate 12-month net worth projection
    net_worth_projection = calculate_projected_wealth(profile, _partial, months=12)

    # Month-by-month series for trajectory charting
    projection_series = calculate_projection_series(profile, _partial, months=12)

    # Per-asset breakdown after 12 months
    per_asset_proj = calculate_per_asset_projections(profile, _partial, months=12)

    # Months to debt-free (based on optimal payments)
    total_debt_payments = sum(debt_allocations.values())
    months_to_debt_free: Optional[float] = None
    if total_liabilities > 0 and total_debt_payments > 0:
        months_to_debt_free = round(total_liabilities / total_debt_payments, 1)

    # Goal progress using TVM-projected total assets vs goal target
    goal_progress_pct: Optional[float] = None
    if profile.goals:
        primary_goal      = list(profile.goals.values())[0]
        total_assets_12m  = sum(per_asset_proj.values())
        goal_progress_pct = round(
            min((total_assets_12m / primary_goal.target_amount) * 100, 100), 1
        )

    # DTI and savings rate
    dti          = round((total_liabilities / (total_income * 12)) * 100, 1) if total_income else 0
    total_alloc  = sum(asset_allocations.values())
    savings_rate = round((total_alloc / total_income) * 100, 1) if total_income else 0

    # Composite Financial Health Score (0–100)
    score = 100.0
    if dti > 36:  score -= 20
    if dti > 50:  score -= 15
    if emergency_gap > 0: score -= 15
    if savings_rate < 10: score -= 10
    if any(r > 0.15 for r in profile.interest_rates.values()): score -= 20
    if S < 0:     score -= 25

    # Alerts
    for d, r in debt_rates.items():
        if r > 0.15:
            alerts.append(
                f"High-interest debt '{d}' at {r*100:.0f}% APR flagged. "
                f"LP allocated ${debt_allocations.get(d, 0):,.0f}/mo."
            )
    if S < 500:
        alerts.append(f"Low monthly surplus ${S:,.0f}. Review expenses.")

    return OptimizationResult(
        user_name                = profile.name,
        risk_constraint          = profile.risk_constraint,
        total_income             = total_income,
        total_expenses           = total_expenses,
        monthly_surplus          = S,
        total_assets             = total_assets,
        total_liabilities        = total_liabilities,
        emergency_fund_contribution = round(emergency_floor, 2),
        debt_allocations         = debt_allocations,
        asset_allocations        = asset_allocations,
        months_to_debt_free      = months_to_debt_free,
        net_worth_projection_12m = net_worth_projection,
        goal_progress_pct        = goal_progress_pct,
        projection_series        = projection_series,          # TVM month-by-month
        per_asset_projections    = per_asset_proj,             # TVM per-asset breakdown
        debt_to_income_ratio     = dti,
        savings_rate_pct         = savings_rate,
        financial_health_score   = round(max(0.0, score), 1),
        alerts                   = alerts,
    )


def run_all(profiles: List[UserProfile]) -> List[OptimizationResult]:
    """Runs LP optimization for every persona and returns all results."""
    return [run_optimization(p) for p in profiles]

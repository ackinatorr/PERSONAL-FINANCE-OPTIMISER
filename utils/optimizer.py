from typing import List, Optional
from models.profile import UserProfile
from models.engine import OptimizationResult
from datetime import date

# Risk multiplier: how aggressively to invest vs. save emergency cash
RISK_MULTIPLIER = {"conservative": 0.2, "moderate": 0.5, "aggressive": 0.8}

# Emergency fund target: months of expenses to keep as liquid buffer
EMERGENCY_FUND_MONTHS = {"conservative": 6, "moderate": 4, "aggressive": 2}

# Interest rate threshold: pay off any debt above this before investing
HIGH_INTEREST_THRESHOLD = 0.08  # 8%


def run_optimization(profile: UserProfile) -> OptimizationResult:
    """Core monthly cash-flow optimizer for a given UserProfile."""

    # ── 1. Basic Financials ─────────────────────────────────────────────────
    total_income = sum(profile.income.values())
    total_expenses = sum(profile.expenses.values())
    monthly_surplus = total_income - total_expenses
    total_assets = sum(profile.assets.values())
    total_liabilities = sum(profile.liabilities.values())

    alerts = []

    # ── 2. Emergency Fund Gap ───────────────────────────────────────────────
    target_months = EMERGENCY_FUND_MONTHS[profile.risk_constraint]
    target_emergency_fund = total_expenses * target_months
    current_emergency_cash = profile.assets.get("savings", 0) + profile.assets.get("checking", 0)
    emergency_gap = max(0, target_emergency_fund - current_emergency_cash)

    # ── 3. Debt Priority Allocation ─────────────────────────────────────────
    # Split debts into high-interest (pay aggressively) vs. low-interest (minimum only)
    high_debts = {k: v for k, v in profile.liabilities.items()
                  if profile.interest_rates.get(k, 0) >= HIGH_INTEREST_THRESHOLD}
    low_debts = {k: v for k, v in profile.liabilities.items()
                 if profile.interest_rates.get(k, 0) < HIGH_INTEREST_THRESHOLD}

    remaining_surplus = monthly_surplus

    # Step A: Minimum emergency fund contribution first
    if emergency_gap > 0:
        emergency_contribution = min(remaining_surplus * 0.25, emergency_gap)
        remaining_surplus -= emergency_contribution
        alerts.append(f"⚠️ Emergency fund gap of ${emergency_gap:,.0f}. Contributing ${emergency_contribution:,.0f}/mo.")
    else:
        emergency_contribution = 0.0

    # Step B: Aggressively pay high-interest debt (avalanche method)
    debt_allocations = {}
    for debt_name, debt_balance in high_debts.items():
        apr = profile.interest_rates.get(debt_name, 0)
        # Monthly minimum = 1% of balance or interest accrued this month, whichever is higher
        min_payment = max(debt_balance * 0.01, debt_balance * apr / 12)
        # Aggressive: allocate up to 40% of remaining surplus toward this debt
        aggressive_payment = min(remaining_surplus * 0.40, debt_balance)
        payment = max(min_payment, aggressive_payment)
        payment = min(payment, debt_balance)  # Can't pay more than owed
        debt_allocations[debt_name] = round(payment, 2)
        remaining_surplus -= payment
        if apr > 0.15:
            alerts.append(f"🚨 High-interest debt '{debt_name}' at {apr*100:.0f}% APR. Prioritizing payoff!")

    # Minimum payments on low-interest debt
    for debt_name, debt_balance in low_debts.items():
        apr = profile.interest_rates.get(debt_name, 0)
        min_payment = max(debt_balance * 0.005, debt_balance * apr / 12)
        payment = min(min_payment, debt_balance)
        debt_allocations[debt_name] = round(payment, 2)
        remaining_surplus -= payment

    # ── 4. Investment Allocation ─────────────────────────────────────────────
    risk_mult = RISK_MULTIPLIER[profile.risk_constraint]
    invest_pool = max(0, remaining_surplus) * risk_mult
    save_pool = max(0, remaining_surplus) * (1 - risk_mult)

    # Distribute investment across expected-return assets (proportional to return rate)
    asset_allocations = {}
    investable_assets = {k: v for k, v in profile.expected_returns.items()
                         if k not in ("checking", "savings")}
    total_return_weight = sum(investable_assets.values()) or 1

    for asset, ret in investable_assets.items():
        weight = ret / total_return_weight
        asset_allocations[asset] = round(invest_pool * weight, 2)

    # Remainder goes to savings
    if save_pool > 0:
        asset_allocations["savings"] = round(save_pool, 2)

    # ── 5. Projections ───────────────────────────────────────────────────────
    # Months to debt-free (simple estimate using avalanche payoff rate)
    total_debt_payments = sum(debt_allocations.values())
    months_to_debt_free = None
    if total_liabilities > 0 and total_debt_payments > 0:
        months_to_debt_free = round(total_liabilities / total_debt_payments, 1)

    # Estimated 12-month net worth change
    avg_return = (sum(r * profile.assets.get(a, 0) for a, r in profile.expected_returns.items())
                  / (total_assets or 1))
    investment_growth_12m = total_assets * avg_return
    new_investments_12m = sum(asset_allocations.values()) * 12
    debt_reduction_12m = total_debt_payments * 12
    net_worth_projection_12m = (
        total_assets + investment_growth_12m + new_investments_12m
        - (total_liabilities - debt_reduction_12m)
    )

    # Goal progress in 12 months
    goal_progress_pct = None
    if profile.goals:
        primary_goal = list(profile.goals.values())[0]
        total_saved_12m = sum(asset_allocations.values()) * 12 + total_assets
        goal_progress_pct = round(min((total_saved_12m / primary_goal.target_amount) * 100, 100), 1)

    # ── 6. Health Indicators ─────────────────────────────────────────────────
    dti = round((total_liabilities / (total_income * 12)) * 100, 1) if total_income > 0 else 0
    savings_rate = round((sum(asset_allocations.values()) / total_income) * 100, 1) if total_income > 0 else 0

    # Composite Financial Health Score (0-100)
    score = 100.0
    if dti > 36: score -= 20       # High DTI penalty
    if dti > 50: score -= 15       # Severe DTI penalty
    if emergency_gap > 0: score -= 15   # No emergency fund penalty
    if savings_rate < 10: score -= 10   # Low savings rate
    if any(r > 0.15 for r in profile.interest_rates.values()): score -= 20  # High-interest debt
    if monthly_surplus < 0: score -= 25  # Negative cash flow

    # ── 7. Low surplus alert ─────────────────────────────────────────────────
    if monthly_surplus < 500:
        alerts.append(f"💡 Low monthly surplus of ${monthly_surplus:,.0f}. Consider reviewing expenses.")

    return OptimizationResult(
        user_name=profile.name,
        risk_constraint=profile.risk_constraint,
        total_income=total_income,
        total_expenses=total_expenses,
        monthly_surplus=monthly_surplus,
        total_assets=total_assets,
        total_liabilities=total_liabilities,
        emergency_fund_contribution=round(emergency_contribution, 2),
        debt_allocations=debt_allocations,
        asset_allocations=asset_allocations,
        months_to_debt_free=months_to_debt_free,
        net_worth_projection_12m=round(net_worth_projection_12m, 2),
        goal_progress_pct=goal_progress_pct,
        debt_to_income_ratio=dti,
        savings_rate_pct=savings_rate,
        financial_health_score=round(max(0, score), 1),
        alerts=alerts
    )


def run_all(profiles: List[UserProfile]) -> List[OptimizationResult]:
    return [run_optimization(p) for p in profiles]

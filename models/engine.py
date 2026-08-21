import pulp
from pydantic import BaseModel
from typing import Dict
from models.profile import UserProfile


class OptimizationResult(BaseModel):
    user_name: str
    monthly_surplus: float
    asset_allocations: Dict[str, float]
    debt_allocations: Dict[str, float]
    status: str


def optimize_allocation(user: UserProfile) -> OptimizationResult:
    total_income = sum(user.income.values())
    total_expenses = sum(user.expenses.values())
    surplus = total_income - total_expenses

    if surplus <= 0:
        return OptimizationResult(
            user_name=user.name,
            monthly_surplus=surplus,
            asset_allocations={},
            debt_allocations={},
            status="Red Alert: Negative Cashflow",
        )

    prob = pulp.LpProblem(f"Optimize_{user.name.replace(' ', '_')}", pulp.LpMaximize)

    asset_vars = {a: pulp.LpVariable(f"asset_{a}", lowBound=0) for a in user.expected_returns}
    debt_vars = {d: pulp.LpVariable(f"debt_{d}", lowBound=0) for d in user.interest_rates}

    prob += pulp.lpSum(asset_vars.values()) + pulp.lpSum(debt_vars.values()) <= surplus, "Max_Surplus"

    for d, var in debt_vars.items():
        min_payment = user.liabilities.get(d, 0) * 0.02
        prob += var >= min_payment, f"Min_Payment_{d}"

    prob += (
        pulp.lpSum([asset_vars[a] * user.expected_returns[a] for a in asset_vars])
        + pulp.lpSum([debt_vars[d] * user.interest_rates[d] for d in debt_vars])
    ), "Objective"

    prob.solve()

    status = pulp.LpStatus[prob.status]
    asset_alloc = {a: round(var.varValue, 2) for a, var in asset_vars.items() if var.varValue and var.varValue > 0}
    debt_alloc = {d: round(var.varValue, 2) for d, var in debt_vars.items() if var.varValue and var.varValue > 0}

    return OptimizationResult(
        user_name=user.name,
        monthly_surplus=surplus,
        asset_allocations=asset_alloc,
        debt_allocations=debt_alloc,
        status=status,
    )

"""
engine.py — Linear Programming Portfolio Optimization Engine
============================================================

Handles strict data typing and core Linear Programming mathematics.
Independently calculates the adjusted surplus and routes it across the five financial branches.
"""

import pulp
from pydantic import BaseModel
from typing import Dict, Any, Optional


# --- DATA MODELS ---
class UserProfile(BaseModel):
    name: str
    income: Dict[str, float]
    expenses: Dict[str, float]
    assets: Dict[str, float]
    liabilities: Dict[str, float]
    interest_rates: Dict[str, float]
    expected_returns: Dict[str, float]
    goals: Dict[str, Any]


class OptimizationResult(BaseModel):
    user_name: str
    adjusted_surplus: float
    allocations: Dict[str, Dict[str, float]]
    status: str


# --- CORE ALGORITHM ---
def optimize_portfolio(user: UserProfile, unexpected_expense: float = 0.0) -> OptimizationResult:
    surplus = sum(user.income.values()) - sum(user.expenses.values()) - unexpected_expense
    
    if surplus <= 0:
        return OptimizationResult(
            user_name=user.name, 
            adjusted_surplus=surplus, 
            allocations={"investments": {}, "debts": {}, "goals": {}, "emergency": {}}, 
            status="🚨 Emergency: Negative Cashflow"
        )
        
    prob = pulp.LpProblem(f"Optimize_{user.name.replace(' ', '_')}", pulp.LpMaximize)
    
    # Decision Variables
    inv_vars = {a: pulp.LpVariable(f"inv_{a}", lowBound=0) for a in user.expected_returns}
    debt_vars = {d: pulp.LpVariable(f"debt_{d}", lowBound=0) for d in user.interest_rates}
    goal_vars = {g: pulp.LpVariable(f"goal_{g}", lowBound=0) for g in user.goals}
    emer_var = pulp.LpVariable("emergency", lowBound=0)
    
    # Constraints
    prob += pulp.lpSum(inv_vars.values()) + pulp.lpSum(debt_vars.values()) + \
            pulp.lpSum(goal_vars.values()) + emer_var <= surplus, "Max_Surplus"
            
    for d, var in debt_vars.items():
        prob += var >= (user.liabilities.get(d, 0) * 0.02), f"Min_Debt_{d}"
        
    prob += emer_var >= (surplus * 0.05), "Min_Emergency"

    # Objective: Maximize returns and goal funding
    prob += pulp.lpSum([inv_vars[a] * user.expected_returns[a] for a in inv_vars]) + \
            pulp.lpSum([debt_vars[d] * user.interest_rates[d] for d in debt_vars]) + \
            pulp.lpSum([goal_vars[g] * 1.2 for g in goal_vars]), "Objective"
            
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    
    allocs = {
        "investments": {a: round(v.varValue, 2) for a, v in inv_vars.items() if v.varValue and v.varValue > 0},
        "debts": {d: round(v.varValue, 2) for d, v in debt_vars.items() if v.varValue and v.varValue > 0},
        "goals": {g: round(v.varValue, 2) for g, v in goal_vars.items() if v.varValue and v.varValue > 0},
        "emergency": {"cash_reserve": round(emer_var.varValue, 2) if emer_var.varValue and emer_var.varValue > 0 else 0.0}
    }
    
    return OptimizationResult(
        user_name=user.name, adjusted_surplus=surplus, allocations=allocs, status=pulp.LpStatus[prob.status]
    )

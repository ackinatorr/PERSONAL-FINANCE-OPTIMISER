from pydantic import BaseModel
from typing import Dict, Optional

class OptimizationResult(BaseModel):
    user_name: str
    risk_constraint: str

    # Summary financials
    total_income: float
    total_expenses: float
    monthly_surplus: float
    total_assets: float
    total_liabilities: float

    # Optimal monthly allocation decisions
    emergency_fund_contribution: float
    debt_allocations: Dict[str, float]       # debt_name -> monthly payment
    asset_allocations: Dict[str, float]      # asset_name -> monthly investment

    # Projected outcomes
    months_to_debt_free: Optional[float]
    net_worth_projection_12m: float
    goal_progress_pct: Optional[float]       # % of primary goal achieved in 12 months

    # Health indicators
    debt_to_income_ratio: float
    savings_rate_pct: float
    financial_health_score: float            # 0-100 composite score

    # Alerts / insights
    alerts: list[str]

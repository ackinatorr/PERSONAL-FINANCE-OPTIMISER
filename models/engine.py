from pydantic import BaseModel
from typing import Dict, Optional, Any

class AdvancedOptimizationResult(BaseModel):
    user_name: str
    adjusted_surplus: float
    allocations: Dict[str, Dict[str, float]] # Grouped by 5 branches: savings, investments, debts, emergency, goals
    status: str

class OptimizationResult(BaseModel):
    user_name: str
    risk_constraint: str
    status: str = "Optimal - Wealth Maximized"

    # Summary financials
    total_income: float
    total_expenses: float
    monthly_surplus: float
    total_assets: float
    total_liabilities: float

    # Unified 5-Branch Allocations: {"investments": {...}, "debts": {...}, "goals": {...}, "emergency": {...}, "savings": {...}}
    allocations: Dict[str, Dict[str, float]] = {}

    # Optimal monthly allocation decisions (flat mappings for backward compatibility)
    emergency_fund_contribution: float = 0.0
    debt_allocations: Dict[str, float] = {}       # debt_name -> monthly payment
    asset_allocations: Dict[str, float] = {}      # asset_name -> monthly investment
    goal_allocations: Dict[str, float] = {}       # goal_name -> monthly funding

    # Projected outcomes (TVM-accurate)
    months_to_debt_free: Optional[float] = None
    net_worth_projection_12m: float = 0.0         # Projected NW after 12 months (TVM)
    goal_progress_pct: Optional[float] = None     # % of primary goal achieved in 12 months

    # Month-by-month NW series {0: current, 1: month1, ..., 12: month12}
    projection_series: Dict[int, float] = {}

    # Per-asset projected balances after 12 months
    per_asset_projections: Dict[str, float] = {}

    # Health indicators
    debt_to_income_ratio: float = 0.0
    savings_rate_pct: float = 0.0
    financial_health_score: float = 0.0           # 0-100 composite score

    # Alerts / insights
    alerts: list[str] = []


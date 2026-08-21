from pydantic import BaseModel
from typing import Dict, Optional
from datetime import date

class Goal(BaseModel):
    target_amount: float
    deadline: date

class UserProfile(BaseModel):
    name: str
    currency: str = "USD"  # Display denomination; amounts are entered in this currency.
    # Using dictionaries to handle multiple streams/types
    income: Dict[str, float]       # e.g., {"salary": 5000, "freelance": 1000}
    expenses: Dict[str, float]     # e.g., {"rent": 1500, "groceries": 400}
    assets: Dict[str, float]       # e.g., {"savings": 10000, "stocks": 5000}
    liabilities: Dict[str, float]  # e.g., {"credit_card": 2000, "student_loan": 15000}
    
    # Keeping interest rates as fixed decimals for the prototype (e.g., 0.18 = 18%)
    interest_rates: Dict[str, float] 
    expected_returns: Dict[str, float]
    
    goals: Dict[str, Goal]
    risk_constraint: str           # "conservative", "moderate", or "aggressive"
    pin_code: Optional[str] = None
    avatar_icon: Optional[str] = "🤵"

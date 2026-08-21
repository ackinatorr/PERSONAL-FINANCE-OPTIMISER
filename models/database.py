from typing import Optional, Dict
from datetime import date
from sqlmodel import SQLModel, Field, JSON

class GoalDB(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="userprofiledb.id")
    name: str
    target_amount: float
    deadline: date

class UserProfileDB(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    
    # Store dynamic streams & balances as JSON columns
    income: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    expenses: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    assets: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    liabilities: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    
    interest_rates: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    expected_returns: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    
    risk_constraint: str = Field(default="moderate")

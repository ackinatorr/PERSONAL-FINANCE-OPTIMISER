from typing import Optional, Dict
from datetime import date, datetime
from sqlmodel import SQLModel, Field, JSON

class AccountDB(SQLModel, table=True):
    """Local sign-in record. Passwords are stored only as salted hashes."""
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class GoalDB(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="userprofiledb.id")
    name: str
    target_amount: float
    deadline: date

class UserProfileDB(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    owner_id: Optional[int] = Field(default=None, foreign_key="accountdb.id", index=True)
    currency: str = Field(default="USD")
    
    # Store dynamic streams & balances as JSON columns
    income: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    expenses: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    assets: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    liabilities: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    
    interest_rates: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    expected_returns: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    
    risk_constraint: str = Field(default="moderate")
    pin_code: Optional[str] = Field(default=None)
    avatar_icon: Optional[str] = Field(default="🤵")

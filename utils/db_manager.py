import json
import base64
import hashlib
import hmac
import os
import sqlite3
from typing import List, Optional
from sqlmodel import SQLModel, Session, create_engine, select
from models.database import AccountDB, UserProfileDB, GoalDB
from models.profile import UserProfile, Goal

DB_FILE = "user_finance.db"
DATABASE_URL = f"sqlite:///{DB_FILE}"

engine = create_engine(DATABASE_URL, echo=False)

def init_db():
    """Creates the local SQLite database tables if they do not exist."""
    SQLModel.metadata.create_all(engine)
    # Lightweight migration for databases created before account ownership existed.
    with sqlite3.connect(DB_FILE) as connection:
        columns = {row[1] for row in connection.execute("PRAGMA table_info(userprofiledb)")}
        if "owner_id" not in columns:
            connection.execute("ALTER TABLE userprofiledb ADD COLUMN owner_id INTEGER")
            connection.commit()
        if "currency" not in columns:
            connection.execute("ALTER TABLE userprofiledb ADD COLUMN currency TEXT DEFAULT 'USD'")
            connection.commit()
        if "pin_code" not in columns:
            connection.execute("ALTER TABLE userprofiledb ADD COLUMN pin_code TEXT")
            connection.commit()
        if "avatar_icon" not in columns:
            connection.execute("ALTER TABLE userprofiledb ADD COLUMN avatar_icon TEXT DEFAULT '🤵'")
            connection.commit()


def _hash_password(password: str, salt: Optional[bytes] = None) -> str:
    """Return a PBKDF2-HMAC password hash. Plaintext passwords are never persisted."""
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 600_000)
    return f"pbkdf2_sha256$600000${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}"


def create_account(username: str, password: str) -> Optional[AccountDB]:
    """Create a local account, returning None when the username is already used."""
    normalized = username.strip().lower()
    if not normalized or len(password) < 8:
        raise ValueError("Use a username and a password with at least 8 characters.")
    with Session(engine) as session:
        if session.exec(select(AccountDB).where(AccountDB.username == normalized)).first():
            return None
        account = AccountDB(username=normalized, password_hash=_hash_password(password))
        session.add(account)
        session.commit()
        session.refresh(account)
        return account


def authenticate_account(username: str, password: str) -> Optional[AccountDB]:
    """Verify a local account password with constant-time comparison."""
    normalized = username.strip().lower()
    with Session(engine) as session:
        account = session.exec(select(AccountDB).where(AccountDB.username == normalized)).first()
        if not account:
            return None
        try:
            _, rounds, salt_b64, _ = account.password_hash.split("$")
            candidate = _hash_password(password, base64.b64decode(salt_b64))
        except (ValueError, TypeError):
            return None
        if not hmac.compare_digest(candidate, account.password_hash):
            return None
        return account

def save_user_profile(profile: UserProfile, owner_id: Optional[int] = None) -> UserProfileDB:
    """Saves or updates a user profile privately in the local database."""
    with Session(engine) as session:
        # Check if user already exists
        statement = select(UserProfileDB).where(
            UserProfileDB.name == profile.name,
            UserProfileDB.owner_id == owner_id,
        )
        db_user = session.exec(statement).first()
        
        if not db_user:
            db_user = UserProfileDB(
                name=profile.name,
                owner_id=owner_id,
                currency=profile.currency,
                income=profile.income,
                expenses=profile.expenses,
                assets=profile.assets,
                liabilities=profile.liabilities,
                interest_rates=profile.interest_rates,
                expected_returns=profile.expected_returns,
                risk_constraint=profile.risk_constraint,
                pin_code=profile.pin_code,
                avatar_icon=profile.avatar_icon or "🤵",
            )
            session.add(db_user)
            session.commit()
            session.refresh(db_user)
        else:
            # Update existing
            db_user.income = profile.income
            db_user.expenses = profile.expenses
            db_user.assets = profile.assets
            db_user.liabilities = profile.liabilities
            db_user.interest_rates = profile.interest_rates
            db_user.expected_returns = profile.expected_returns
            db_user.risk_constraint = profile.risk_constraint
            db_user.currency = profile.currency
            db_user.pin_code = profile.pin_code
            db_user.avatar_icon = profile.avatar_icon or "🤵"
            session.add(db_user)
            session.commit()
        
        # Save goals
        for g_name, g_obj in profile.goals.items():
            g_statement = select(GoalDB).where(GoalDB.user_id == db_user.id, GoalDB.name == g_name)
            existing_goal = session.exec(g_statement).first()
            if not existing_goal:
                db_goal = GoalDB(
                    user_id=db_user.id,
                    name=g_name,
                    target_amount=g_obj.target_amount,
                    deadline=g_obj.deadline
                )
                session.add(db_goal)
            else:
                existing_goal.target_amount = g_obj.target_amount
                existing_goal.deadline = g_obj.deadline
                session.add(existing_goal)
        session.commit()
        session.refresh(db_user)
        return db_user

def get_user_profile(name: str, owner_id: Optional[int] = None) -> Optional[UserProfile]:
    """Retrieves a user profile privately from the local database."""
    with Session(engine) as session:
        statement = select(UserProfileDB).where(
            UserProfileDB.name == name,
            UserProfileDB.owner_id == owner_id,
        )
        db_user = session.exec(statement).first()
        if not db_user:
            return None
        
        goals_statement = select(GoalDB).where(GoalDB.user_id == db_user.id)
        db_goals = session.exec(goals_statement).all()
        
        goals_dict = {
            g.name: Goal(target_amount=g.target_amount, deadline=g.deadline)
            for g in db_goals
        }
        
        return UserProfile(
            name=db_user.name,
            currency=db_user.currency or "USD",
            income=db_user.income,
            expenses=db_user.expenses,
            assets=db_user.assets,
            liabilities=db_user.liabilities,
            interest_rates=db_user.interest_rates,
            expected_returns=db_user.expected_returns,
            goals=goals_dict,
            risk_constraint=db_user.risk_constraint,
            pin_code=db_user.pin_code,
            avatar_icon=db_user.avatar_icon or "🤵",
        )


def list_account_profiles(owner_id: int) -> List[UserProfileDB]:
    """Return the signed-in user's profiles, newest profile first."""
    with Session(engine) as session:
        statement = select(UserProfileDB).where(UserProfileDB.owner_id == owner_id).order_by(UserProfileDB.id.desc())
        return list(session.exec(statement).all())


def get_account_profile(profile_id: int, owner_id: int) -> Optional[UserProfile]:
    """Retrieve a profile only if it belongs to the authenticated account."""
    with Session(engine) as session:
        db_user = session.exec(select(UserProfileDB).where(
            UserProfileDB.id == profile_id,
            UserProfileDB.owner_id == owner_id,
        )).first()
        if not db_user:
            return None
        db_goals = session.exec(select(GoalDB).where(GoalDB.user_id == db_user.id)).all()
        return UserProfile(
            name=db_user.name, currency=db_user.currency or "USD", income=db_user.income, expenses=db_user.expenses,
            assets=db_user.assets, liabilities=db_user.liabilities,
            interest_rates=db_user.interest_rates, expected_returns=db_user.expected_returns,
            goals={g.name: Goal(target_amount=g.target_amount, deadline=g.deadline) for g in db_goals},
            risk_constraint=db_user.risk_constraint,
            pin_code=db_user.pin_code,
            avatar_icon=db_user.avatar_icon or "🤵",
        )

def seed_db_from_json(json_path: str = "data/mock_personas.json"):
    """Seeds the local SQLite database from mock personas if empty."""
    init_db()
    with Session(engine) as session:
        count = session.exec(select(UserProfileDB)).all()
        if len(count) == 0:
            with open(json_path, 'r') as f:
                data = json.load(f)
            for item in data:
                profile = UserProfile(**item)
                save_user_profile(profile)
            print("Local database initialized and seeded successfully!")

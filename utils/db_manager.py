import os
import json
from typing import List, Optional
from sqlmodel import SQLModel, Session, create_engine, select
from models.database import UserProfileDB, GoalDB
from models.profile import UserProfile, Goal

DB_FILE = "user_finance.db"
DATABASE_URL = f"sqlite:///{DB_FILE}"

engine = create_engine(DATABASE_URL, echo=False)

def init_db():
    """Creates the local SQLite database tables if they do not exist."""
    SQLModel.metadata.create_all(engine)

def save_user_profile(profile: UserProfile) -> UserProfileDB:
    """Saves or updates a user profile privately in the local database."""
    with Session(engine) as session:
        # Check if user already exists
        statement = select(UserProfileDB).where(UserProfileDB.name == profile.name)
        db_user = session.exec(statement).first()
        
        if not db_user:
            db_user = UserProfileDB(
                name=profile.name,
                income=profile.income,
                expenses=profile.expenses,
                assets=profile.assets,
                liabilities=profile.liabilities,
                interest_rates=profile.interest_rates,
                expected_returns=profile.expected_returns,
                risk_constraint=profile.risk_constraint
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

def get_user_profile(name: str) -> Optional[UserProfile]:
    """Retrieves a user profile privately from the local database."""
    with Session(engine) as session:
        statement = select(UserProfileDB).where(UserProfileDB.name == name)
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
            income=db_user.income,
            expenses=db_user.expenses,
            assets=db_user.assets,
            liabilities=db_user.liabilities,
            interest_rates=db_user.interest_rates,
            expected_returns=db_user.expected_returns,
            goals=goals_dict,
            risk_constraint=db_user.risk_constraint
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

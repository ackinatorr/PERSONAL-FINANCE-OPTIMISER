"""Tests for the private SQLite persistence layer (db_manager)."""

import pytest


def test_save_and_get_roundtrip(aggressive_saver, monkeypatch, tmp_path):
    """A profile saved to the DB can be read back with identical fields."""
    monkeypatch.chdir(tmp_path)  # DB file (relative path) lands in tmp dir
    from utils.db_manager import init_db, save_user_profile, get_user_profile

    init_db()
    saved = save_user_profile(aggressive_saver)
    assert saved is not None

    loaded = get_user_profile(aggressive_saver.name)
    assert loaded is not None
    assert loaded.name == aggressive_saver.name
    assert loaded.income == aggressive_saver.income
    assert loaded.expenses == aggressive_saver.expenses
    assert loaded.assets == aggressive_saver.assets
    assert loaded.liabilities == aggressive_saver.liabilities
    assert loaded.interest_rates == aggressive_saver.interest_rates
    assert loaded.expected_returns == aggressive_saver.expected_returns
    assert loaded.risk_constraint == aggressive_saver.risk_constraint
    # Goals survive persistence with both target and deadline intact
    assert set(loaded.goals.keys()) == set(aggressive_saver.goals.keys())
    for name, g in aggressive_saver.goals.items():
        assert loaded.goals[name].target_amount == g.target_amount
        assert loaded.goals[name].deadline == g.deadline


def test_get_unknown_returns_none(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    from utils.db_manager import get_user_profile

    assert get_user_profile("Definitely Not A Persona") is None


def test_update_existing_profile(aggressive_saver, monkeypatch, tmp_path):
    """Saving the same profile name again updates (does not duplicate) it."""
    monkeypatch.chdir(tmp_path)
    from utils.db_manager import init_db, save_user_profile, get_user_profile

    init_db()
    save_user_profile(aggressive_saver.model_copy(deep=True))

    updated = aggressive_saver.model_copy(deep=True)
    updated.income = {"salary": 9999.0}
    save_user_profile(updated)

    reloaded = get_user_profile(aggressive_saver.name)
    assert reloaded.income == {"salary": 9999.0}
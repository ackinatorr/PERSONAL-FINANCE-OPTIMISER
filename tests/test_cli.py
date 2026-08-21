"""Tests for the headless CLI."""

import json
from pathlib import Path

import pytest

from cli import main, _serialize_result, _render_text
from models.engine import OptimizationResult

# Absolute path to the shipped mock data so tests survive chdir to tmp_path.
DATA = str(Path(__file__).resolve().parent.parent / "data" / "mock_personas.json")


def test_json_output_is_valid(aggressive_saver, monkeypatch, tmp_path, capsys):
    # Run main() against a temp cwd so the SQLite DB is created there.
    monkeypatch.chdir(tmp_path)
    rc = main(["--persona", "Aarav", "--json", "--data", DATA])
    out = capsys.readouterr().out
    data = json.loads(out)  # must parse
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "user_name" in data[0]
    assert data[0]["financial_health_score"] >= 0
    assert rc == 0


def test_text_output_readable(aggressive_saver, monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    rc = main(["--persona", "Aarav", "--data", DATA])
    out = capsys.readouterr().out
    assert "=== Aarav - Aggressive Saver" in out
    assert "$" in out
    assert rc == 0


def test_unknown_persona_returns_nonzero(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    rc = main(["--persona", "NobodyHere", "--data", DATA])
    assert rc == 1


def test_serialize_result_roundtrips(aggressive_saver, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    from utils.optimizer import run_optimization

    res: OptimizationResult = run_optimization(aggressive_saver)
    d = _serialize_result(res)
    # projection_series keys are stringified for JSON
    assert d["net_worth_projection_12m"] > 0
    assert isinstance(d["projection_series"], dict)
    assert "0" in d["projection_series"]


def test_render_text_includes_status(aggressive_saver, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    from utils.optimizer import run_optimization

    res = run_optimization(aggressive_saver)
    text = _render_text([res])
    assert "Optimal" in text or "Emergency" in text
    assert "Monthly Surplus" in text
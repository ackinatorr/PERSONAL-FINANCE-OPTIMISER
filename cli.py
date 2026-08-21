"""Command-line interface for the Personal Finance Optimiser engine.

Runs the full LP optimisation + TVM projection pipeline headlessly (no
Streamlit, no auto-opening dashboard), which is handy for scripts, cron jobs,
and CI. Examples:

    python cli.py                          # all personas, human-readable
    python cli.py --persona "Aarav"        # single persona match
    python cli.py --json                   # machine-readable output (stdout)
    python cli.py --months 24              # 2-year TVM projection window
"""

import argparse
import contextlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from models.engine import OptimizationResult
from utils.db_manager import init_db, seed_db_from_json, get_user_profile
from utils.optimizer import run_optimization

DATA_FILE = "data/mock_personas.json"
# Robust default: prefer the file next to the package source; falls back to a
# plain relative path if that is remapped (e.g. when installed as a wheel).
_MODULE_DIR = Path(__file__).resolve().parent
_PKG_DATA = _MODULE_DIR / "data" / "mock_personas.json"
DEFAULT_DATA = str(_PKG_DATA) if _PKG_DATA.is_file() else DATA_FILE
PERSONA_NAMES = [
    "Persona A - Debt Heavyweight",
    "Persona B - Volatile Freelancer",
    "Aarav - Aggressive Saver",
]


def _serialize_result(res: OptimizationResult) -> Dict[str, Any]:
    """Converts an OptimizationResult into a plain JSON-serialisable dict."""
    return {
        "user_name": res.user_name,
        "risk_constraint": res.risk_constraint,
        "status": res.status,
        "total_income": res.total_income,
        "total_expenses": res.total_expenses,
        "monthly_surplus": res.monthly_surplus,
        "total_assets": res.total_assets,
        "total_liabilities": res.total_liabilities,
        "allocations": res.allocations,
        "emergency_fund_contribution": res.emergency_fund_contribution,
        "debt_allocations": res.debt_allocations,
        "asset_allocations": res.asset_allocations,
        "goal_allocations": res.goal_allocations,
        "months_to_debt_free": res.months_to_debt_free,
        "net_worth_projection_12m": res.net_worth_projection_12m,
        "goal_progress_pct": res.goal_progress_pct,
        "projection_series": {str(k): v for k, v in (res.projection_series or {}).items()},
        "per_asset_projections": res.per_asset_projections,
        "debt_to_income_ratio": res.debt_to_income_ratio,
        "savings_rate_pct": res.savings_rate_pct,
        "financial_health_score": res.financial_health_score,
        "alerts": res.alerts,
    }


def _render_text(results: List[OptimizationResult]) -> str:
    """Formats results as a readable block per persona."""
    lines: List[str] = []
    for res in results:
        lines.append(f"=== {res.user_name} ({res.risk_constraint}) ===")
        lines.append(f"  Status                : {res.status}")
        lines.append(f"  Monthly Surplus       : ${res.monthly_surplus:>10,.2f}")
        lines.append(f"  Financial Health      : {res.financial_health_score}/100")
        lines.append(f"  Net Worth (12M)       : ${res.net_worth_projection_12m:>12,.2f}"
                     if res.net_worth_projection_12m else
                     "  Net Worth (12M)       : n/a")
        lines.append(f"  Debt-to-Income        : {res.debt_to_income_ratio:.1f}%")
        lines.append(f"  Savings Rate          : {res.savings_rate_pct:.1f}%")
        if res.months_to_debt_free:
            lines.append(f"  Months to Debt-Free   : {res.months_to_debt_free}")
        if res.goal_progress_pct is not None:
            lines.append(f"  Goal Progress (12M)   : {res.goal_progress_pct}%")
        for alert in res.alerts:
            lines.append(f"  [!!] {alert}")
        lines.append("")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="finance-optimiser",
        description="Headless Personal Finance Optimiser pipeline.",
    )
    parser.add_argument("--data", default=DEFAULT_DATA, help="JSON personas file")
    parser.add_argument(
        "--persona",
        help="Only optimise personas whose name contains this substring "
             "(case-insensitive). Default: all.",
    )
    parser.add_argument("--unexpected-expense", type=float, default=0.0,
                        help="One-time unexpected expense applied to each persona.")
    parser.add_argument("--json", action="store_true",
                        help="Emit machine-readable JSON to stdout.")
    args = parser.parse_args(argv)

    # Redirect informational DB-seed messages to stderr so stdout stays clean
    # for --json consumers (pipes, jq, cron logging).
    with contextlib.redirect_stdout(sys.stderr):
        init_db()
        seed_db_from_json(args.data)

    candidates = PERSONA_NAMES
    if args.persona:
        needle = args.persona.lower()
        candidates = [n for n in PERSONA_NAMES if needle in n.lower()]
        if not candidates:
            print(f"[ERROR] No persona matches '{args.persona}'.", file=sys.stderr)
            return 1

    results: List[OptimizationResult] = []
    for name in candidates:
        profile = get_user_profile(name)
        if profile:
            res = run_optimization(profile, unexpected_expense=args.unexpected_expense)
            results.append(res)

    if not results:
        print("[ERROR] No profiles loaded. Check the personas file.", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps([_serialize_result(r) for r in results], indent=2))
    else:
        print(_render_text(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
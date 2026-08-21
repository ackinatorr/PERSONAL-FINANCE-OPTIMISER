"""
Personal Finance Optimiser — Main Pipeline
==========================================

Pipeline Stages:
  1. DATA PARSING   : Load JSON profiles → validate with Pydantic UserProfile models
                      → persist to private local SQLite DB (via db_manager)
  2. LP ENGINE      : For each profile, solve the Linear Programming problem:
                        Maximize Z = sum(x_i * r_i) + sum(y_j * c_j)
                        Subject to:
                          sum(x_i) + sum(y_j) <= S (monthly surplus)
                          y_j >= 0.02 * L_j         (minimum debt payments)
                          y_j <= L_j                (cannot overpay)
                          x_i >= 0                  (non-negative investments)
  3. VISUALISATION  : Generate interactive dark-mode HTML dashboard
                      (Health Gauges | Allocations | Net Worth | Projections |
                       Risk Matrix | Goal Progress)
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")

# ── Library Imports ──────────────────────────────────────────────────────────
import json
from typing import List

from models.profile import UserProfile                      # Pydantic data model
from models.engine import OptimizationResult               # LP result model
from utils.db_manager import (                             # Private SQLite layer
    init_db,
    seed_db_from_json,
    get_user_profile,
    save_user_profile,
)
from utils.optimizer import run_optimization, run_all      # PuLP LP engine
from utils.visuals import show_dashboard                   # Plotly dashboard
from utils.scenarios import (                              # Scenario stress engine
    run_all_scenarios,
    plot_scenario_comparison,
    plot_scenario_plotly,
)


# ── Config ───────────────────────────────────────────────────────────────────
DATA_FILE = "data/mock_personas.json"

PERSONA_NAMES = [
    "Persona A - Debt Heavyweight",
    "Persona B - Volatile Freelancer",
    "Aarav - Aggressive Saver",
]


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 1 — DATA PARSING
# ═══════════════════════════════════════════════════════════════════════════════
def stage_data_parsing(json_path: str) -> List[UserProfile]:
    """
    Reads raw JSON financial profiles, validates them with Pydantic,
    seeds the private local SQLite database, and returns typed UserProfile objects.
    """
    print("\n[STAGE 1] Data Parsing & Private DB Seeding")
    print("-" * 50)

    # Initialize and seed local SQLite DB (idempotent — skips if already seeded)
    init_db()
    seed_db_from_json(json_path)

    profiles: List[UserProfile] = []
    for name in PERSONA_NAMES:
        profile = get_user_profile(name)
        if profile:
            print(f"  [OK] Loaded from DB : {profile.name}")
            print(f"       Income streams  : {list(profile.income.keys())}")
            print(f"       Liabilities     : {list(profile.liabilities.keys())}")
            print(f"       Risk profile    : {profile.risk_constraint}")
            profiles.append(profile)
        else:
            print(f"  [!!] Not found      : {name}")

    print(f"\n  {len(profiles)} profile(s) ready for optimization.\n")
    return profiles


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 2 — LINEAR PROGRAMMING ENGINE
# ═══════════════════════════════════════════════════════════════════════════════
def stage_lp_engine(profiles: List[UserProfile]) -> List[OptimizationResult]:
    """
    Runs the PuLP LP optimizer on every profile.

    Objective:
        Maximize Z = sum(x_i * r_i) + sum(y_j * c_j)
        where x_i = investment allocation to asset i (yield = expected return r_i)
              y_j = debt payment for liability j    (yield = interest avoided c_j)

    Constraints:
        [C1]  sum(x_i) + sum(y_j)  <=  S   (budget: monthly surplus)
        [C2]  y_j  >=  0.02 * L_j          (minimum 2% debt payment)
        [C3]  y_j  <=  L_j                 (cannot overpay debt)
        [C4]  x_i  >=  0                   (non-negative investment)
    """
    print("[STAGE 2] Linear Programming Optimization Engine")
    print("-" * 50)
    print("  Model : Maximize Z = sum(x_i * r_i) + sum(y_j * c_j)")
    print("  [C1]    sum(x_i) + sum(y_j) <= S  (surplus budget)")
    print("  [C2]    y_j >= 0.02 * L_j         (min debt payment)")
    print("  [C3]    y_j <= L_j                (no overpayment)")
    print("  [C4]    x_i >= 0                  (non-negative)")
    print()

    results = run_all(profiles)

    for res in results:
        S = res.monthly_surplus
        print(f"  >> {res.name if hasattr(res, 'name') else res.user_name}")
        print(f"     Surplus (S)          : ${res.monthly_surplus:>10,.2f}")
        print(f"     Emergency Reserve    : ${res.emergency_fund_contribution:>10,.2f} /mo")
        print(f"     Debt Allocations     : {res.debt_allocations}")
        print(f"     Asset Allocations    : {res.asset_allocations}")
        print(f"     Net Worth in 12M     : ${res.net_worth_projection_12m:>10,.2f}")
        print(f"     Financial Health     : {res.financial_health_score}/100")
        if res.goal_progress_pct is not None:
            print(f"     Goal Progress (12M)  : {res.goal_progress_pct}%")
        if res.months_to_debt_free:
            print(f"     Months to Debt-Free  : {res.months_to_debt_free}")
        if res.alerts:
            for alert in res.alerts:
                print(f"     [!] {alert}")
        print()

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 3 — VISUALISATION
# ═══════════════════════════════════════════════════════════════════════════════
def stage_visualisation(results: List[OptimizationResult], extra_figs: list = []):
    """
    Generates and opens the interactive Plotly dark-mode HTML dashboard.
    Extra Plotly figures (e.g. scenario charts) are appended as a separate section.
    """
    print("[STAGE 3] Generating Interactive Dashboard")
    print("-" * 50)
    show_dashboard(results, extra_figs=extra_figs)


# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 4 — SCENARIO STRESS TESTING
# ═══════════════════════════════════════════════════════════════════
def stage_scenario_testing(
    profiles: List[UserProfile],
    results: List[OptimizationResult],
):
    """
    Runs all financial shock scenarios for each persona:
      - Interest Rate Hike  (+6% on highest-rate debt)
      - Income Drop         (-25% all streams)
      - Expense Shock       (-$5,000 from liquid savings)
    Generates per-persona seaborn comparison charts saved as PNGs.
    """
    print("[STAGE 4] Scenario Stress Testing")
    print("-" * 50)

    scenario_figs = []                    # Collect Plotly figs for dashboard

    for profile, base_result in zip(profiles, results):
        print(f"  Running scenarios for: {profile.name}")
        df = run_all_scenarios(profile, base_result)

        # Console table
        print(df.to_string(index=False))
        print()

        # Static seaborn chart (saved as PNG)
        png_path = f"scenario_{profile.name.split()[0].lower()}.png"
        plot_scenario_comparison(df, profile.name, output_path=png_path)

        # Plotly chart for embedding in HTML dashboard
        fig = plot_scenario_plotly(df, profile.name)
        scenario_figs.append(fig)

    return scenario_figs


# ═══════════════════════════════════════════════════════════════════════════════
# PIPELINE ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════
def run_pipeline(json_path: str = DATA_FILE):
    """
    Master pipeline:
      Stage 1: Data Parsing  -> private SQLite DB
      Stage 2: LP Engine     -> OptimizationResult list
      Stage 4: Scenarios     -> Stress test + seaborn PNGs + Plotly charts
      Stage 3: Visualisation -> Full HTML dashboard (core + scenario charts)
    """
    print("=" * 60)
    print("   Personal Finance Optimiser -- Full Pipeline")
    print("=" * 60)

    # Stage 1: Parse & persist data
    profiles = stage_data_parsing(json_path)
    if not profiles:
        print("[ERROR] No profiles loaded. Pipeline halted.")
        return

    # Stage 2: LP optimization
    results = stage_lp_engine(profiles)

    # Stage 4: Scenario stress testing (before dashboard)
    scenario_figs = stage_scenario_testing(profiles, results)

    # Stage 3: Launch dashboard with scenario charts embedded
    stage_visualisation(results, extra_figs=scenario_figs)

    print("[DONE] Pipeline complete.")


if __name__ == "__main__":
    run_pipeline()

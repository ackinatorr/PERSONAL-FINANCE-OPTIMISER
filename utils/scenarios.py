"""
utils/scenarios.py — Scenario Handling & Stress Testing Engine
===============================================================

Handles changing financial conditions by:
  1. Deep-copying the user profile (never mutates live data)
  2. Applying a financial shock (rate hike / income drop / expense surge)
  3. Re-running the LP optimization on the modified profile
  4. Re-computing TVM wealth projection
  5. Comparing base vs. stressed results

Scenarios Supported:
  - simulate_rate_hike()    : Interest rate spike on a specific debt
  - simulate_income_drop()  : Sudden percentage reduction in income
  - simulate_expense_shock(): One-time unexpected expense depletes assets
  - run_all_scenarios()     : Runs all shocks and returns a comparison table
"""

import copy
import pandas as pd
from typing import Dict, Tuple, List

from models.profile import UserProfile
from models.engine import OptimizationResult
from utils.optimizer import run_optimization          # LP engine (correct reference)
from models.projection import calculate_projected_wealth  # TVM projection


# Seaborn/Matplotlib are only needed for the static comparison charts and are
# imported lazily inside plot_scenario_comparison so the core stress-test
# engine remains importable without the full graphics stack installed.


# ── Type alias ───────────────────────────────────────────────────────────────
ScenarioResult = Tuple[OptimizationResult, float]    # (opt_result, net_worth_12m)


# ═══════════════════════════════════════════════════════════════════════════════
# SCENARIO 1: Interest Rate Hike
# ═══════════════════════════════════════════════════════════════════════════════
def simulate_rate_hike(
    user: UserProfile,
    target_debt: str,
    new_rate: float,
) -> ScenarioResult:
    """
    Simulates a central-bank interest rate hike on a specific liability.
    Deep copy prevents overwriting live DB data during demo.

    Args:
        user        : Original UserProfile (immutable — deep copy is made)
        target_debt : Key in user.liabilities (e.g. 'credit_card')
        new_rate    : New annual interest rate as decimal (e.g. 0.28 = 28%)

    Returns:
        (OptimizationResult, projected_net_worth_12m)
    """
    mod_user = user.model_copy(deep=True)                  # Pydantic v2 deep copy
    mod_user.interest_rates[target_debt] = new_rate

    new_opt  = run_optimization(mod_user)
    new_nw   = calculate_projected_wealth(mod_user, new_opt, months=12)

    return new_opt, new_nw


# ═══════════════════════════════════════════════════════════════════════════════
# SCENARIO 2: Income Drop
# ═══════════════════════════════════════════════════════════════════════════════
def simulate_income_drop(
    user: UserProfile,
    drop_pct: float = 0.25,
) -> ScenarioResult:
    """
    Simulates a sudden reduction in all income streams (e.g. job loss, layoff).

    Args:
        user     : Original UserProfile
        drop_pct : Fraction of income lost (0.25 = 25% drop)
    """
    mod_user = user.model_copy(deep=True)
    mod_user.income = {
        k: round(v * (1 - drop_pct), 2)
        for k, v in mod_user.income.items()
    }

    new_opt = run_optimization(mod_user)
    new_nw  = calculate_projected_wealth(mod_user, new_opt, months=12)

    return new_opt, new_nw


# ═══════════════════════════════════════════════════════════════════════════════
# SCENARIO 3: Unexpected Expense Shock
# ═══════════════════════════════════════════════════════════════════════════════
def simulate_expense_shock(
    user: UserProfile,
    shock_amount: float,
    liquid_asset: str = "savings",
) -> ScenarioResult:
    """
    Simulates an unexpected one-time expense (medical bill, emergency repair)
    drawn from a liquid asset, then re-optimizes.

    Args:
        user          : Original UserProfile
        shock_amount  : Amount of unexpected expense (e.g. 5000.0)
        liquid_asset  : Asset to draw from first (default: 'savings')
    """
    mod_user = user.model_copy(deep=True)
    current_balance = mod_user.assets.get(liquid_asset, 0.0)
    mod_user.assets[liquid_asset] = max(0.0, current_balance - shock_amount)

    new_opt = run_optimization(mod_user)
    new_nw  = calculate_projected_wealth(mod_user, new_opt, months=12)

    return new_opt, new_nw


# ═══════════════════════════════════════════════════════════════════════════════
# MASTER: Run All Scenarios for a User
# ═══════════════════════════════════════════════════════════════════════════════
def run_all_scenarios(
    user: UserProfile,
    base_result: OptimizationResult,
) -> pd.DataFrame:
    """
    Runs all stress scenarios against a base OptimizationResult.
    Returns a comparison DataFrame for dashboard or console output.
    """
    base_nw = calculate_projected_wealth(user, base_result, months=12)

    rows = [{"Scenario": "Base (Optimised)", "Net Worth (12M)": base_nw,
             "Health Score": base_result.financial_health_score,
             "Monthly Surplus": base_result.monthly_surplus}]

    # --- Rate Hike: apply to first high-interest debt if any ---
    hi_debts = [d for d, r in user.interest_rates.items() if r >= 0.08]
    if hi_debts:
        target = hi_debts[0]
        hiked_rate = user.interest_rates[target] + 0.06   # +6% hike
        opt_hike, nw_hike = simulate_rate_hike(user, target, hiked_rate)
        rows.append({
            "Scenario": f"Rate Hike (+6%) on '{target}'",
            "Net Worth (12M)": nw_hike,
            "Health Score": opt_hike.financial_health_score,
            "Monthly Surplus": opt_hike.monthly_surplus,
        })

    # --- Income Drop: 25% reduction ---
    opt_drop, nw_drop = simulate_income_drop(user, drop_pct=0.25)
    rows.append({
        "Scenario": "Income Drop (-25%)",
        "Net Worth (12M)": nw_drop,
        "Health Score": opt_drop.financial_health_score,
        "Monthly Surplus": opt_drop.monthly_surplus,
    })

    # --- Expense Shock: $5,000 emergency ---
    opt_shock, nw_shock = simulate_expense_shock(user, shock_amount=5000.0)
    rows.append({
        "Scenario": "Emergency Expense ($5,000)",
        "Net Worth (12M)": nw_shock,
        "Health Score": opt_shock.financial_health_score,
        "Monthly Surplus": opt_shock.monthly_surplus,
    })

    return pd.DataFrame(rows)


# ═══════════════════════════════════════════════════════════════════════════════
# VISUALISATION: Seaborn/Matplotlib Static Comparison Chart
# ═══════════════════════════════════════════════════════════════════════════════
def plot_scenario_comparison(
    scenario_df: pd.DataFrame,
    persona_name: str,
    output_path: str = "scenario_comparison.png",
):
    """
    Renders a seaborn bar chart comparing base vs. stressed net worth
    and saves to file (Agg backend — no display required).
    """
    import seaborn as sns
    import matplotlib

    matplotlib.use("Agg")                     # Non-interactive backend (saves to file)
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor("#0f1117")

    palette = ["#10b981" if i == 0 else "#ef4444"
               for i in range(len(scenario_df))]

    # Chart A: Net Worth comparison
    sns.set_theme(style="darkgrid")
    ax1 = axes[0]
    ax1.set_facecolor("#1a1d2e")
    sns.barplot(
        data=scenario_df,
        x="Scenario", y="Net Worth (12M)",
        palette=palette, ax=ax1
    )
    ax1.set_title(f"1-Year Net Worth: Base vs. Stress\n({persona_name})",
                  color="white", fontsize=12, fontweight="bold")
    ax1.set_xlabel("Scenario", color="#94a3b8", fontsize=9)
    ax1.set_ylabel("Projected Net Worth ($)", color="#94a3b8", fontsize=9)
    ax1.tick_params(colors="white", labelsize=8)
    ax1.yaxis.label.set_color("white")
    ax1.xaxis.label.set_color("white")
    plt.setp(ax1.get_xticklabels(), rotation=15, ha="right", color="white")

    # Annotate bars with values
    for bar, val in zip(ax1.patches, scenario_df["Net Worth (12M)"]):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + abs(bar.get_height()) * 0.02,
            f"${val:,.0f}",
            ha="center", va="bottom", color="white", fontsize=8
        )

    # Chart B: Health Score comparison
    ax2 = axes[1]
    ax2.set_facecolor("#1a1d2e")
    score_palette = [
        "#10b981" if s >= 70 else ("#f59e0b" if s >= 40 else "#ef4444")
        for s in scenario_df["Health Score"]
    ]
    sns.barplot(
        data=scenario_df,
        x="Scenario", y="Health Score",
        palette=score_palette, ax=ax2
    )
    ax2.set_title(f"Financial Health Score: Base vs. Stress\n({persona_name})",
                  color="white", fontsize=12, fontweight="bold")
    ax2.set_ylim(0, 110)
    ax2.axhline(70, linestyle="--", color="#10b981", linewidth=1, label="Healthy (70)")
    ax2.axhline(40, linestyle="--", color="#f59e0b", linewidth=1, label="At Risk (40)")
    ax2.legend(facecolor="#1a1d2e", labelcolor="white", fontsize=8)
    ax2.tick_params(colors="white", labelsize=8)
    ax2.yaxis.label.set_color("white")
    ax2.xaxis.label.set_color("white")
    plt.setp(ax2.get_xticklabels(), rotation=15, ha="right", color="white")

    plt.tight_layout(pad=3)
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="#0f1117")
    plt.close()
    print(f"[OK] Scenario chart saved: {output_path}")
    return output_path


# ═══════════════════════════════════════════════════════════════════════════════
# VISUALISATION: Plotly Interactive Scenario Chart (for dashboard injection)
# ═══════════════════════════════════════════════════════════════════════════════
def plot_scenario_plotly(scenario_df: pd.DataFrame, persona_name: str):
    """
    Returns a Plotly figure for embedding in the HTML dashboard.
    """
    import plotly.express as px

    BG = "#0f1117"
    CARD = "#1a1d2e"
    TEXT = "#e2e8f0"

    colors = [
        "#10b981" if row["Scenario"] == "Base (Optimised)" else "#ef4444"
        for _, row in scenario_df.iterrows()
    ]

    fig = px.bar(
        scenario_df,
        x="Scenario", y="Net Worth (12M)",
        color="Scenario",
        text=scenario_df["Net Worth (12M)"].apply(lambda v: f"${v:,.0f}"),
        title=f"Scenario Stress Test: 1-Year Net Worth Impact ({persona_name})",
        color_discrete_sequence=colors,
    )
    fig.update_traces(textposition="outside", textfont=dict(color=TEXT))
    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor=CARD,
        font=dict(family="Inter, sans-serif", color=TEXT),
        showlegend=False,
        margin=dict(l=40, r=40, t=60, b=80),
    )
    return fig

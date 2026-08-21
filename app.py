"""
app.py — updated wiring for editorial UI theme and hero
- apply_theme() is called early to inject design tokens
- hero replaced with render_hero(...) using a placeholder SVG in data/
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date
from typing import Optional
import warnings
warnings.filterwarnings("ignore")

# ── Internal modules ────────────────────────────────────────────────────────
from models.profile import UserProfile, Goal
from models.engine import OptimizationResult
from utils.db_manager import init_db, seed_db_from_json, get_user_profile, save_user_profile
from utils.optimizer import run_optimization, optimize_full_profile
from models.projection import (
    calculate_projected_wealth,
    calculate_projection_series,
    calculate_per_asset_projections,
)
from utils.scenarios import (
    simulate_rate_hike,
    simulate_income_drop,
    simulate_expense_shock,
    run_all_scenarios,
)
from utils.pdf_generator import generate_allocation_pdf
from utils.ai_data_flow import render_ai_data_flow

# New UI theme & components
from utils.ui_theme import apply_theme
from utils.ui_components import render_hero
from utils.ui_cards import render_glass_cards
from utils.scroll_effects import inject_scroll_effects

# ── Page Config ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Personal Finance Optimiser",
    page_icon="$",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply global theme tokens & CSS
apply_theme()

# ── ENVIRONMENT SETUP — Init DB once per session
@st.cache_resource(show_spinner="Initialising private database...")
def setup_environment():
    """Idempotent: creates tables and seeds DB from JSON if empty."""
    try:
        init_db()
        seed_db_from_json("data/mock_personas.json")
        return True
    except Exception as e:
        st.error(f"DB init failed: {e}")
        return False

setup_environment()

# Initialize scroll effects (Lenis + GSAP ScrollTrigger)
inject_scroll_effects()

# ════════════════════════════════════════════════════════════════
# FRONT POP-UP DIALOG — USER PROFILE REGISTRATION ACCORDING TO MODEL SCHEMAS
# ════════════════════════════════════════════════════════════════
@st.dialog("👤 Register User Profile (Model Requirements)")
def profile_popup_dialog():
    st.write("Fill in your financial parameters according to `UserProfile` model requirements.")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name", value="Aditiya Kumar")
        risk_profile = st.selectbox("Risk Constraint Profile", ["conservative", "moderate", "aggressive"])
        salary = st.number_input("Monthly Salary Income ($)", min_value=0.0, value=6000.0, step=200.0)
        secondary_inc = st.number_input("Monthly Secondary Income ($)", min_value=0.0, value=1200.0, step=100.0)
        living_exp = st.number_input("Monthly Living Expenses ($)", min_value=0.0, value=2800.0, step=100.0)

    with col2:
        savings_bal = st.number_input("Cash / Savings Balance ($)", min_value=0.0, value=12000.0, step=500.0)
        invest_bal = st.number_input("Investments / Stocks Balance ($)", min_value=0.0, value=8000.0, step=500.0)
        cc_debt = st.number_input("Credit Card Liability ($)", min_value=0.0, value=4000.0, step=500.0)
        cc_apr = st.slider("Credit Card APR (%)", 0.05, 0.35, 0.18, 0.01, format="%.0f%%")
        stock_return = st.slider("Investments Return (% p.a.)", 0.01, 0.25, 0.10, 0.01, format="%.0f%%")

    st.markdown("#### Primary Financial Goal Requirement")
    g_col1, g_col2, g_col3 = st.columns(3)
    with g_col1:
        goal_name = st.text_input("Goal Name", value="house_downpayment")
    with g_col2:
        goal_target = st.number_input("Target Amount ($)", min_value=0.0, value=30000.0, step=1000.0)
    with g_col3:
        goal_deadline = st.date_input("Deadline Date", value=date(2027, 12, 31))

    if st.button("🚀 Save & Activate Profile", type="primary", use_container_width=True):
        new_profile = UserProfile(
            name=name,
            income={"salary": salary, "secondary": secondary_inc} if secondary_inc > 0 else {"salary": salary},
            expenses={"living": living_exp},
            assets={"savings": savings_bal, "stocks": invest_bal} if invest_bal > 0 else {"savings": savings_bal},
            liabilities={"credit_card": cc_debt} if cc_debt > 0 else {},
            interest_rates={"credit_card": cc_apr} if cc_debt > 0 else {},
            expected_returns={"stocks": stock_return, "savings": 0.04} if invest_bal > 0 else {"savings": 0.04},
            goals={goal_name: Goal(target_amount=goal_target, deadline=goal_deadline)},
            risk_constraint=risk_profile,
        )
        save_user_profile(new_profile)
        st.session_state["active_custom_profile"] = new_profile
        st.session_state["selected_persona_name"] = name
        st.success(f"Profile for '{name}' created and saved to private SQLite DB!")
        st.rerun()


# ════════════════════════════════════════════════════════════════
# SIDEBAR — Persona Selector & Profile Input
# ════════════════════════════════════════════════════════════════
PERSONA_NAMES = [
    "Persona A - Debt Heavyweight",
    "Persona B - Volatile Freelancer",
    "Aarav - Aggressive Saver",
]

with st.sidebar:
    st.markdown("## Profile Selection")

    if st.button("✨ Open Registration Form (Pop-up)", type="primary", use_container_width=True):
        profile_popup_dialog()

    st.markdown("---")
    mode = st.radio("Mode", ["Load existing persona", "Enter custom profile"], index=0)

    if mode == "Load existing persona":
        if "active_custom_profile" in st.session_state and st.session_state["active_custom_profile"]:
            profile = st.session_state["active_custom_profile"]
            st.info(f"Active Profile: **{profile.name}**")
        else:
            selected_name = st.selectbox("Select Persona", PERSONA_NAMES)
            profile: Optional[UserProfile] = get_user_profile(selected_name)
            if profile is None:
                st.error(f"Profile '{selected_name}' not found in DB.")
                st.stop()

    else:
        st.markdown("### Custom Profile Builder")
        c_name         = st.text_input("Full Name", value="My Custom Profile")
        c_salary       = st.number_input("Monthly Salary ($)", min_value=0.0, value=5000.0, step=100.0)
        c_expenses     = st.number_input("Monthly Expenses ($)", min_value=0.0, value=2500.0, step=100.0)
        c_savings      = st.number_input("Savings Balance ($)", min_value=0.0, value=8000.0, step=500.0)
        c_cc_debt      = st.number_input("Credit Card Debt ($)", min_value=0.0, value=3000.0, step=500.0)
        c_cc_rate      = st.slider("Credit Card APR", 0.05, 0.35, 0.20, 0.01, format="%.0f%%",
                                   help="Annual interest rate on credit card")
        c_risk         = st.selectbox("Risk Profile", ["conservative", "moderate", "aggressive"])
        c_goal_name    = st.text_input("Primary Goal Name", value="emergency_fund")
        c_goal_target  = st.number_input("Goal Target Amount ($)", min_value=0.0, value=15000.0, step=500.0)
        c_goal_date    = st.date_input("Goal Deadline", value=date(2027, 12, 31))

        profile = UserProfile(
            name           = c_name,
            income         = {"salary": c_salary},
            expenses       = {"living": c_expenses},
            assets         = {"savings": c_savings},
            liabilities    = {"credit_card": c_cc_debt},
            interest_rates = {"credit_card": c_cc_rate},
            expected_returns = {"savings": 0.04},
            goals          = {c_goal_name: Goal(
                                target_amount=c_goal_target,
                                deadline=c_goal_date,
                              )},
            risk_constraint = c_risk,
        )
        if st.button("Save to Private DB"):
            save_user_profile(profile)
            st.success(f"Saved '{profile.name}' to local database!")


    st.divider()
    st.markdown("### Dynamic Challenges")

    # Challenge A: Income Cut
    sim_income_cut = st.checkbox("Trigger Income Cut / Pay Slash")
    income_cut_pct = st.slider("Income Cut (%)", 5, 50, 20) if sim_income_cut else 0.0

    # Challenge B: Unexpected Expenses
    sim_expense = st.checkbox("Trigger Unexpected Expense")
    unexp_amount = st.slider("Expense Amount ($)", 100, 5000, 1500, step=100) if sim_expense else 0.0

    # Challenge C: Debt Interest Rate Surge
    sim_rate_surge = st.checkbox("Trigger Interest Rate Surge")
    rate_surge_pct = st.slider("Rate Surge (+%)", 1, 15, 5) if sim_rate_surge else 0.0

    # Challenge D: New Financial Goals
    sim_new_goal = st.checkbox("Add Sudden Financial Goal")
    if sim_new_goal:
        st.info("Added Goal: CGPSC Mains Prep ($2,500)")

    st.divider()
    st.markdown("### Projection Settings")
    projection_months = st.slider("Projection Months", 6, 36, 12, step=3)

    st.divider()
    st.markdown("### Static Stress Tests")
    rate_hike_pct  = st.slider("Rate Hike (+%)", 1, 15, 6, 1, help="Additional APR % applied to highest-rate debt")
    income_drop_pct = st.slider("Income Drop (%)", 5, 50, 25, 5, help="% reduction in all income streams")
    expense_shock_amt = st.number_input("Expense Shock ($)", min_value=0.0, value=5000.0, step=500.0,
                                        help="One-time unexpected expense drawn from savings")


# ════════════════════════════════════════════════════════════════
# DYNAMIC PROFILE MUTATION & RUN ENGINE
# ════════════════════════════════════════════════════════════════
active_user = profile.model_copy(deep=True)

if sim_income_cut and income_cut_pct > 0:
    for k in active_user.income:
        active_user.income[k] = round(active_user.income[k] * (1.0 - (income_cut_pct / 100.0)), 2)

if sim_rate_surge and rate_surge_pct > 0:
    for d in active_user.interest_rates:
        active_user.interest_rates[d] = round(active_user.interest_rates[d] + (rate_surge_pct / 100.0), 4)

if sim_new_goal:
    active_user.goals["CGPSC_Mains_Prep"] = Goal(target_amount=2500.0, deadline=date(2026, 6, 1))

adv_result  = optimize_full_profile(active_user, unexpected_expense=unexp_amount)
result      = run_optimization(active_user, unexpected_expense=unexp_amount)
proj_series = calculate_projection_series(active_user, result, months=projection_months)
per_asset   = calculate_per_asset_projections(active_user, result, months=projection_months)


# ════════════════════════════════════════════════════════════════
# HERO — now using editorial component
# ════════════════════════════════════════════════════════════════
# Render editorial hero using the new UI component. Returns True if the fallback Streamlit button is pressed.
hero_clicked = render_hero(
    eyebrow="Optimise • Project • Protect",
    headline=f"Design your financial future with calm conviction.",
    subhead=f"A mathematical optimizer that balances growth, liquidity and risk — treated like a crafted editorial plan.",
    cta_text="Run My Plan",
    image_url="data/hero_placeholder.svg",
)

# 01 — AI DATA FLOW Neural Network Particle Animation
render_ai_data_flow(insight_text=f"Optimal Strategy Generated for {active_user.name} • Score: {result.financial_health_score}/100")

# Render glass cards (they include the `reveal` class for scroll-reveal)
render_glass_cards(
    snapshot_text=f"Monthly surplus: ${result.monthly_surplus:,.0f} • Savings rate: {result.savings_rate_pct}%",
    projection_text=f"Net worth in {projection_months}M: ${calculate_projected_wealth(active_user, result, months=projection_months):,.0f}",
    height=320,
)

col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.caption("⚡ 5-Branch LP Engine: Solving for Savings, Investments, Debts, Emergency Reserves & Goals")
with col_h2:
    if st.button("👤 Register New User Profile (Pop-up)", type="primary", use_container_width=True):
        profile_popup_dialog()

# (rest of file unchanged — tabs, charts, export, etc.)

"""
app.py — Personal Finance Optimiser | Streamlit Dashboard
===========================================================

Pipeline wired into Streamlit:
  1. DATA LAYER    : Load personas from private SQLite DB (db_manager)
                     OR let user upload / manually enter a new profile
  2. LP ENGINE     : Run PuLP optimization on selected profile
  3. TVM PROJECTION: Month-by-month compound interest wealth forecast
  4. SCENARIO ENGINE: Rate Hike / Income Drop / Expense Shock stress tests
  5. VISUALISATION : Interactive Plotly charts rendered in Streamlit tabs

Run with:
    streamlit run app.py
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
from utils.db_manager import (
    init_db, seed_db_from_json, get_user_profile, save_user_profile,
    create_account, authenticate_account, list_account_profiles, get_account_profile,
)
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

# ── Page Config ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Personal Finance Optimiser",
    page_icon="$",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
  :root {
    --ink: #f1f5f9;
    --muted: #94a3b8;
    --paper: #08090d;
    --surface: #0d1017;
    --line: rgba(0, 243, 255, 0.2);
    --teal: #00f3ff;
    --teal-dark: #00c4cf;
    --gold: #ffb800;
    --purple: #bd00ff;
  }
  html, body, [class*="css"] { font-family: 'Manrope', sans-serif; background-color: #08090d !important; color: #f1f5f9 !important; }
  [data-testid="stAppViewContainer"] { background: radial-gradient(circle at 50% 0%, #121824 0%, #08090d 100%) !important; color: #f1f5f9 !important; }
  [data-testid="stHeader"] { background: rgba(13, 16, 23, 0.85) !important; }
  .block-container { max-width: 1440px; padding-top: 2.15rem !important; padding-bottom: 3rem !important; }

  section[data-testid="stSidebar"] { background: #0b0e14 !important; border-right: 1px solid rgba(0, 243, 255, 0.2) !important; box-shadow: 5px 0 25px rgba(0, 0, 0, 0.6); }
  section[data-testid="stSidebar"] * { color: #f1f5f9 !important; }
  section[data-testid="stSidebar"] [data-baseweb="select"] > div,
  section[data-testid="stSidebar"] [data-baseweb="input"] > div { background: rgba(15, 23, 42, 0.8) !important; border-color: rgba(0, 243, 255, 0.3) !important; color: #f1f5f9 !important; }
  section[data-testid="stSidebar"] hr { border-color: rgba(0, 243, 255, 0.15) !important; }

  .hero-banner { position: relative; overflow: hidden; background: linear-gradient(135deg, rgba(124, 58, 237, 0.9) 0%, rgba(0, 243, 255, 0.75) 50%, rgba(255, 0, 127, 0.85) 100%) !important; border-radius: 22px !important; padding: 34px 38px !important; margin-bottom: 20px !important; color: #fff !important; box-shadow: 0 0 35px rgba(0, 243, 255, 0.3), 0 0 60px rgba(124, 58, 237, 0.25) !important; backdrop-filter: blur(16px) !important; animation: rise-in .55s ease-out both; }
  .hero-banner::after { content: ''; position: absolute; width: 360px; height: 360px; right: -135px; top: -245px; border: 42px solid rgba(255,255,255,.07); border-radius: 50%; }
  .hero-banner h1 { position: relative; font-size: clamp(1.8rem, 3vw, 2.45rem) !important; font-weight: 800 !important; letter-spacing: -1.2px; margin: 0 !important; text-shadow: 0 0 15px rgba(255, 255, 255, 0.8); }
  .hero-banner p { position: relative; max-width: 760px; font-size: .96rem !important; opacity: .95 !important; margin: 10px 0 0 !important; font-weight: 500 !important; }

  [data-testid="stMetric"] { background: rgba(15, 23, 42, 0.75) !important; border: 1px solid rgba(0, 243, 255, 0.3) !important; border-radius: 16px !important; padding: 17px !important; min-height: 126px; box-shadow: 0 0 20px rgba(0, 243, 255, 0.12), inset 0 0 15px rgba(0, 243, 255, 0.05) !important; backdrop-filter: blur(12px) !important; transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease; animation: rise-in .45s ease-out both; }
  [data-testid="stMetric"]:hover { border-color: #00f3ff !important; box-shadow: 0 0 30px rgba(0, 243, 255, 0.3) !important; transform: translateY(-3px); }
  [data-testid="stMetricLabel"] { color: #94a3b8 !important; font-size: .72rem !important; font-weight: 800 !important; letter-spacing: .08em; text-transform: uppercase; }
  [data-testid="stMetricValue"] { color: #00f3ff !important; font-family: 'DM Mono', monospace !important; font-weight: 700 !important; font-size: 1.52rem !important; letter-spacing: -.05em; text-shadow: 0 0 12px rgba(0, 243, 255, 0.5); }
  [data-testid="stMetricDelta"] { font-size: .76rem !important; font-weight: 700 !important; }

  div.stButton > button { background: linear-gradient(135deg, #00f3ff 0%, #bd00ff 100%) !important; color: #fff !important; border: none !important; border-radius: 10px !important; padding: .58rem 1rem !important; font-family: 'Manrope', sans-serif !important; font-weight: 800 !important; box-shadow: 0 0 20px rgba(0, 243, 255, 0.35), 0 0 35px rgba(189, 0, 255, 0.25) !important; transition: transform .2s ease, box-shadow .2s ease !important; }
  div.stButton > button:hover { box-shadow: 0 0 30px rgba(0, 243, 255, 0.6), 0 0 50px rgba(189, 0, 255, 0.4) !important; transform: translateY(-1px); }
  div.stButton > button:focus { box-shadow: 0 0 0 3px rgba(0, 243, 255, 0.4) !important; }
  button[data-testid="stBaseButton-primaryFormSubmit"] { background: linear-gradient(135deg, #00f3ff 0%, #bd00ff 100%) !important; border: none !important; color: #fff !important; border-radius: 10px !important; font-family: 'Manrope', sans-serif !important; font-weight: 800 !important; box-shadow: 0 0 20px rgba(0, 243, 255, 0.35) !important; }
  button[data-testid="stBaseButton-primaryFormSubmit"]:hover { box-shadow: 0 0 30px rgba(0, 243, 255, 0.6) !important; }
  [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { background: rgba(15, 23, 42, 0.8) !important; color: #f1f5f9 !important; border: 1px solid rgba(0, 243, 255, 0.25) !important; border-radius: 10px !important; }
  [data-testid="stTextInput"] label p, [data-testid="stNumberInput"] label p { color: #94a3b8 !important; font-weight: 700 !important; }

  [role="tablist"] { gap: 28px; border-bottom: 1px solid rgba(0, 243, 255, 0.2); }
  [data-testid="stTab"] { color: #94a3b8 !important; font-weight: 700 !important; padding: .75rem 0 !important; }
  [data-testid="stTab"] p { color: inherit !important; }
  [data-testid="stTab"][aria-selected="true"] { color: #00f3ff !important; text-shadow: 0 0 8px rgba(0, 243, 255, 0.4); }
  [data-testid="stTab"] .react-aria-SelectionIndicator { background-color: #00f3ff !important; box-shadow: 0 0 10px #00f3ff; }
  [data-testid="stDataFrame"], [data-testid="stJson"] { background: #0d1017 !important; border: 1px solid rgba(0, 243, 255, 0.2); border-radius: 14px; overflow: hidden; }
  [data-testid="stExpander"] { background: #0d1017 !important; border: 1px solid rgba(0, 243, 255, 0.2); border-radius: 14px; }
  .stProgress > div > div > div > div { background: linear-gradient(90deg, #00f3ff, #bd00ff) !important; box-shadow: 0 0 12px rgba(0, 243, 255, 0.5); }
  .alert-box { background: rgba(15, 23, 42, 0.8) !important; border: 1px solid rgba(0, 243, 255, 0.3) !important; border-left: 4px solid #00f3ff !important; border-radius: 12px !important; padding: 14px 18px !important; margin-bottom: 12px !important; color: #f1f5f9 !important; font-size: .9rem !important; box-shadow: 0 0 18px rgba(0, 243, 255, 0.15) !important; }
  [data-testid="stCaptionContainer"] { color: #94a3b8 !important; }
  .auth-shell { max-width: 940px; margin: 8vh auto 0; }
  .auth-intro { background: linear-gradient(125deg, #10243e, #126f70); border-radius: 24px; color: white; padding: 46px; box-shadow: 0 20px 50px rgba(16,36,62,.18); }
  .auth-intro h1 { font-size: clamp(2rem, 4vw, 3rem); letter-spacing: -1.5px; margin: 0 0 10px; }
  .auth-intro p { opacity: .82; line-height: 1.7; max-width: 520px; }
  .profile-chooser { max-width: 1040px; margin: 8vh auto 0; text-align: center; }
  .profile-chooser h1 { font-size: clamp(2rem, 4vw, 3rem); letter-spacing: -1.4px; margin-bottom: 8px; }
  .profile-avatar { width: 112px; height: 112px; display: grid; place-items: center; margin: 0 auto 12px; border-radius: 18px; background: linear-gradient(135deg, #1b5264, #0d8b84); color: white; font-size: 2.55rem; font-weight: 800; box-shadow: 0 12px 24px rgba(13,139,132,.18); transition: transform .2s ease; }
  .profile-avatar.add { background: #f1f5f7; color: #0d8b84; border: 1px dashed #8bbeb9; box-shadow: none; }
  .profile-avatar:hover { transform: translateY(-3px); }
  @keyframes rise-in { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
  @media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; } }
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# ENVIRONMENT SETUP — Init DB once per session
# ════════════════════════════════════════════════════════════════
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


# ══════════════════════════════════════════════════════════════════════════════
# ACCOUNT ACCESS & PROFILE MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════
def _start_session(account_id: int, username: str) -> None:
    st.session_state["account_id"] = account_id
    st.session_state["account_username"] = username
    st.session_state.pop("selected_profile_id", None)


def render_auth_screen() -> None:
    st.markdown('<div class="auth-shell">', unsafe_allow_html=True)
    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("""<div class="auth-intro"><h1>Your finances, kept personal.</h1><p>Create a private local account, then add separate profiles for yourself, family members, or different financial plans. Your password is stored only as a secure salted hash.</p></div>""", unsafe_allow_html=True)
    with right:
        sign_in, create = st.tabs(["Sign in", "Create account"])
        with sign_in:
            with st.form("sign_in_form"):
                username = st.text_input("Username", key="login_username")
                password = st.text_input("Password", type="password", key="login_password")
                if st.form_submit_button("Sign in", type="primary", use_container_width=True):
                    account = authenticate_account(username, password)
                    if account:
                        _start_session(account.id, account.username)
                        st.rerun()
                    st.error("Incorrect username or password.")
        with create:
            with st.form("create_account_form"):
                username = st.text_input("Choose a username", key="signup_username")
                password = st.text_input("Create a password", type="password", key="signup_password", help="Use at least 8 characters.")
                confirm_password = st.text_input("Confirm password", type="password", key="signup_confirm")
                if st.form_submit_button("Create secure account", type="primary", use_container_width=True):
                    if password != confirm_password:
                        st.error("Passwords do not match.")
                    else:
                        try:
                            account = create_account(username, password)
                            if account:
                                _start_session(account.id, account.username)
                                st.rerun()
                            st.error("That username is already in use.")
                        except ValueError as error:
                            st.error(str(error))
    st.markdown('</div>', unsafe_allow_html=True)


@st.dialog("Create a financial profile")
def profile_popup_dialog():
    st.caption("Each profile has its own balances, goals, and optimisation plan.")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Profile name", value="My Financial Plan")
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

    if st.button("Save profile", type="primary", use_container_width=True):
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
        saved_profile = save_user_profile(new_profile, owner_id=st.session_state["account_id"])
        st.session_state["selected_profile_id"] = saved_profile.id
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PROFILE CHOOSER — NETFLIX-STYLE ACCOUNT PROFILES
# ══════════════════════════════════════════════════════════════════════════════
if "account_id" not in st.session_state:
    render_auth_screen()
    st.stop()

account_id = st.session_state["account_id"]
account_profiles = list_account_profiles(account_id)

if "selected_profile_id" not in st.session_state:
    st.markdown('<div class="profile-chooser"><h1>Who is planning today?</h1><p>Choose a profile to continue, or add a new one.</p>', unsafe_allow_html=True)
    profile_columns = st.columns(4)
    for index, db_profile in enumerate(account_profiles):
        with profile_columns[index % 4]:
            initial = (db_profile.name.strip() or "P")[0].upper()
            st.markdown(f'<div class="profile-avatar">{initial}</div>', unsafe_allow_html=True)
            if st.button(db_profile.name, key=f"choose_profile_{db_profile.id}", use_container_width=True):
                st.session_state["selected_profile_id"] = db_profile.id
                st.rerun()
    with profile_columns[len(account_profiles) % 4]:
        st.markdown('<div class="profile-avatar add">+</div>', unsafe_allow_html=True)
        if st.button("Add profile", key="add_profile", use_container_width=True):
            profile_popup_dialog()
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

profile = get_account_profile(st.session_state["selected_profile_id"], account_id)
if profile is None:
    st.session_state.pop("selected_profile_id", None)
    st.rerun()

with st.sidebar:
    st.markdown(f"## {profile.name}")
    st.caption(f"Signed in as {st.session_state['account_username']}")
    if st.button("Switch profile", use_container_width=True):
        st.session_state.pop("selected_profile_id", None)
        st.rerun()
    if st.button("Sign out", use_container_width=True):
        st.session_state.clear()
        st.rerun()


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
# HERO BANNER
# ════════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="hero-banner">
  <h1>Personal Finance Optimiser</h1>
  <p>A clear, balanced route to your next financial milestone &nbsp;|&nbsp; Profile: <strong>{active_user.name}</strong> &nbsp;|&nbsp; Plan status: <strong>{result.status}</strong></p>
</div>
""", unsafe_allow_html=True)

col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.caption("Your plan balances savings, investments, debt repayment, emergency reserves, and goals.")
with col_h2:
    if st.button("👤 Register New User Profile (Pop-up)", type="primary", use_container_width=True):
        profile_popup_dialog()




# ════════════════════════════════════════════════════════════════
# TOP KPI STRIP
# ════════════════════════════════════════════════════════════════
k1, k2, k3, k4, k5 = st.columns(5)

health_status = "Excellent" if result.financial_health_score >= 70 else ("Good" if result.financial_health_score >= 40 else "Fair")

k1.metric("Monthly Surplus",      f"${result.monthly_surplus:,.0f}")
k2.metric("Financial Health",     f"{health_status} ({result.financial_health_score}/100)")
k3.metric(f"Net Worth ({projection_months}M)", f"${calculate_projected_wealth(active_user, result, months=projection_months):,.0f}")
k4.metric("Debt-to-Income",       f"{result.debt_to_income_ratio}%",
          delta=f"{'Below' if result.debt_to_income_ratio <= 36 else 'Above'} safe 36%",
          delta_color="normal" if result.debt_to_income_ratio <= 36 else "inverse")
k5.metric("Savings Rate",         f"{result.savings_rate_pct}%",
          delta=f"{'Above' if result.savings_rate_pct >= 20 else 'Below'} 20% target",
          delta_color="normal" if result.savings_rate_pct >= 20 else "inverse")

st.divider()


# ════════════════════════════════════════════════════════════════
# TABS
# ════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "Allocation & Wealth",
    "Projections",
    "Scenario Stress Tests",
    "Raw Data",
])


# ─── TAB 1: Allocation & Wealth ───────────────────────────────────────────────
with tab1:
    col_a, col_b = st.columns(2)

    # 5-Branch Monthly Allocation Breakdown
    with col_a:
        alloc_data = []
        if result.allocations:
            # 1. Emergency
            for item, amt in result.allocations.get("emergency", {}).items():
                if amt > 0: alloc_data.append({"Category": f"Emergency: {item}", "Amount": amt})
            # 2. Savings
            for item, amt in result.allocations.get("savings", {}).items():
                if amt > 0: alloc_data.append({"Category": f"Savings: {item}", "Amount": amt})
            # 3. Investments
            for item, amt in result.allocations.get("investments", {}).items():
                if amt > 0: alloc_data.append({"Category": f"Invest: {item}", "Amount": amt})
            # 4. Debts
            for item, amt in result.allocations.get("debts", {}).items():
                if amt > 0: alloc_data.append({"Category": f"Debt: {item}", "Amount": amt})
            # 5. Goals
            for item, amt in result.allocations.get("goals", {}).items():
                if amt > 0: alloc_data.append({"Category": f"Goal: {item}", "Amount": amt})
        else:
            if result.emergency_fund_contribution > 0:
                alloc_data.append({"Category": "Emergency Reserve", "Amount": result.emergency_fund_contribution})
            for asset, amt in result.asset_allocations.items():
                if amt > 0: alloc_data.append({"Category": f"Invest: {asset}", "Amount": amt})
            for debt, amt in result.debt_allocations.items():
                if amt > 0: alloc_data.append({"Category": f"Debt: {debt}", "Amount": amt})

        if alloc_data:
            df_alloc = pd.DataFrame(alloc_data)
            fig_alloc = px.pie(
                df_alloc, values="Amount", names="Category",
                title="5-Branch Monthly Surplus Allocation",
                color_discrete_sequence=["#0d8b84", "#2f6f9f", "#c99336", "#7b6ba8", "#d06f53"],
                hole=0.45,
            )
            fig_alloc.update_layout(
                paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                font=dict(color="#10243e", family="Manrope"),
                legend=dict(bgcolor="rgba(255,255,255,0)", font=dict(color="#61738a")),
            )
            st.plotly_chart(fig_alloc, use_container_width=True)

    # Net Worth Snapshot
    with col_b:
        current_nw = result.total_assets - result.total_liabilities
        future_nw  = calculate_projected_wealth(profile, result, months=projection_months)
        df_nw = pd.DataFrame([
            {"Period": "Current", "Net Worth": current_nw},
            {"Period": f"In {projection_months} Months", "Net Worth": future_nw},
        ])
        fig_nw = px.bar(
            df_nw, x="Period", y="Net Worth",
            title="Net Worth: Now vs. Projected",
            color="Period",
            color_discrete_map={"Current": "#7b6ba8", f"In {projection_months} Months": "#0d8b84"},
            text_auto=".3s",
        )
        fig_nw.update_layout(
            paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
            font=dict(color="#10243e", family="Manrope"),
            showlegend=False,
        )
        st.plotly_chart(fig_nw, use_container_width=True)

    # Per-Asset Breakdown Table
    st.markdown("#### Per-Asset Projected Balances")
    asset_rows = [
        {
            "Asset": a,
            "Current Balance ($)": profile.assets.get(a, 0.0),
            "Expected Return (% p.a.)": f"{profile.expected_returns.get(a, 0)*100:.1f}%",
            "Monthly Allocation ($)": result.asset_allocations.get(a, 0.0),
            f"Projected Balance at {projection_months}M ($)": v,
        }
        for a, v in per_asset.items()
    ]
    if asset_rows:
        st.dataframe(pd.DataFrame(asset_rows), use_container_width=True, hide_index=True)


# ─── TAB 2: Projections ──────────────────────────────────────────────────────
with tab2:
    # TVM Month-by-Month Net Worth Trajectory
    df_proj = pd.DataFrame([
        {"Month": m, "Net Worth ($)": nw}
        for m, nw in proj_series.items()
    ])
    fig_proj = px.line(
        df_proj, x="Month", y="Net Worth ($)",
        title=f"TVM Net Worth Trajectory — {projection_months} Months",
        markers=True, line_shape="spline",
        color_discrete_sequence=["#0d8b84"],
    )
    fig_proj.add_hline(
        y=result.total_assets - result.total_liabilities,
        line_dash="dot", line_color="#c99336",
        annotation_text="Current Net Worth",
        annotation_font_color="#9b7026",
    )
    fig_proj.update_traces(line_width=3, marker_size=8,
                           fill="tozeroy", fillcolor="rgba(13, 139, 132, 0.12)")
    fig_proj.update_layout(
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font=dict(color="#10243e", family="Manrope"),
        xaxis=dict(tickmode="linear", dtick=1 if projection_months <= 12 else 3),
        yaxis_tickprefix="$",
    )
    st.plotly_chart(fig_proj, use_container_width=True)

    # Goal Progress
    if profile.goals:
        st.markdown("#### Primary Goal Progress")
        primary_goal_name = list(profile.goals.keys())[0]
        primary_goal      = list(profile.goals.values())[0]
        pct = result.goal_progress_pct or 0.0
        st.progress(min(pct / 100, 1.0), text=f"**{primary_goal_name}** — ${primary_goal.target_amount:,.0f} by {primary_goal.deadline} — {pct}% on track")


# ─── TAB 3: Scenario Stress Tests ─────────────────────────────────────────────
with tab3:
    st.markdown("### Financial Shock Scenarios")
    st.caption("Each scenario deep-copies your profile — live data is never mutated.")

    # Run all scenarios
    scenario_df = run_all_scenarios(profile, result)

    # Override with sidebar settings for custom amounts
    base_nw = calculate_projected_wealth(profile, result, months=12)

    # Rate Hike scenario (use sidebar rate)
    hi_debts = [d for d, r in profile.interest_rates.items() if r >= 0.08]
    if hi_debts:
        target_debt  = hi_debts[0]
        new_rate     = profile.interest_rates[target_debt] + (rate_hike_pct / 100)
        _, hike_nw   = simulate_rate_hike(profile, target_debt, new_rate)

    # Income Drop scenario (use sidebar %)
    _, drop_nw = simulate_income_drop(profile, drop_pct=income_drop_pct / 100)

    # Expense Shock scenario (use sidebar amount)
    _, shock_nw = simulate_expense_shock(profile, shock_amount=expense_shock_amt)

    # Build display dataframe from sidebar values
    sc_rows = [{"Scenario": "Base (Optimised)", "Net Worth 12M ($)": base_nw}]
    if hi_debts:
        sc_rows.append({"Scenario": f"Rate Hike +{rate_hike_pct}% on '{target_debt}'", "Net Worth 12M ($)": hike_nw})
    sc_rows.append({"Scenario": f"Income Drop -{income_drop_pct}%", "Net Worth 12M ($)": drop_nw})
    sc_rows.append({"Scenario": f"Expense Shock -${expense_shock_amt:,.0f}", "Net Worth 12M ($)": shock_nw})
    df_sc = pd.DataFrame(sc_rows)

    colors = ["#0ea5e9" if row["Scenario"] == "Base (Optimised)" else "#f87171"
              for _, row in df_sc.iterrows()]

    fig_sc = px.bar(
        df_sc, x="Scenario", y="Net Worth 12M ($)",
        title="Scenario Impact: 1-Year Net Worth Comparison",
        text=df_sc["Net Worth 12M ($)"].apply(lambda v: f"${v:,.0f}"),
        color="Scenario",
        color_discrete_sequence=colors,
    )
    fig_sc.update_traces(textposition="outside", textfont_size=11)
    fig_sc.update_layout(
        paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff",
        font=dict(color="#1e293b", family="Inter"),
        showlegend=False,
        yaxis_tickprefix="$",
    )
    st.plotly_chart(fig_sc, use_container_width=True)

    # Impact delta table
    st.markdown("#### Impact vs. Base")
    df_sc["Delta vs Base ($)"] = df_sc["Net Worth 12M ($)"] - base_nw
    df_sc["Impact"] = df_sc["Delta vs Base ($)"].apply(
        lambda d: "No change" if d == 0 else f"{'Decrease' if d < 0 else 'Increase'} ${abs(d):,.0f}"
    )
    st.dataframe(df_sc[["Scenario", "Net Worth 12M ($)", "Impact"]], use_container_width=True, hide_index=True)


# ─── TAB 4: Raw Data ───────────────────────────────────────────────────────
with tab4:
    col_r1, col_r2 = st.columns(2)

    with col_r1:
        st.markdown("#### Profile")
        st.json({
            "name":            profile.name,
            "risk_constraint": profile.risk_constraint,
            "income":          profile.income,
            "expenses":        profile.expenses,
            "assets":          profile.assets,
            "liabilities":     profile.liabilities,
            "interest_rates":  profile.interest_rates,
            "expected_returns":profile.expected_returns,
            "goals":           {k: {"target": v.target_amount, "deadline": str(v.deadline)}
                                for k, v in profile.goals.items()},
        })

    with col_r2:
        st.markdown("#### LP Optimization Result")
        st.json({
            "monthly_surplus":           result.monthly_surplus,
            "emergency_fund_contribution": result.emergency_fund_contribution,
            "debt_allocations":          result.debt_allocations,
            "asset_allocations":         result.asset_allocations,
            "net_worth_12m":             result.net_worth_projection_12m,
            "goal_progress_pct":         result.goal_progress_pct,
            "months_to_debt_free":       result.months_to_debt_free,
            "debt_to_income_ratio":      result.debt_to_income_ratio,
            "savings_rate_pct":          result.savings_rate_pct,
            "financial_health_score":    result.financial_health_score,
            "alerts":                    result.alerts,
        })

    st.markdown("#### Month-by-Month Projection")
    st.dataframe(
        pd.DataFrame([{"Month": m, "Net Worth ($)": f"${nw:,.2f}"}
                      for m, nw in proj_series.items()]),
        use_container_width=True, hide_index=True,
    )

# ── Alerts Footer ─────────────────────────────────────────────────────────
if result.alerts:
    st.divider()
    st.markdown("#### Alerts & Insights")
    for alert in result.alerts:
        st.markdown(f'<div class="alert-box">{alert}</div>', unsafe_allow_html=True)


# --- EXPORT SECTION ---
st.markdown("---")
st.subheader("Export Financial Plan")
st.write("Generate a structured PDF document of this optimized allocation.")

# Generate PDF only when the user is ready
if st.button("Prepare PDF Report"):
    with st.spinner("Generating document..."):
        pdf_path = generate_allocation_pdf(adv_result)
        
        with open(pdf_path, "rb") as pdf_file:
            pdf_bytes = pdf_file.read()
            
        st.download_button(
            label="Download Plan",
            data=pdf_bytes,
            file_name=f"{active_user.name.replace(' ', '_')}_optimized_plan.pdf",
            mime="application/pdf"
        )

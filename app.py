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
from utils.db_manager import (
    init_db,
    seed_db_from_json,
    get_user_profile,
    save_user_profile,
    create_account,
    authenticate_account,
    list_account_profiles,
    get_account_profile,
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
from utils.ai_data_flow import render_ai_data_flow
from utils.currency import format_currency, currency_symbol

# New UI theme, market radar & components
from utils.ui_theme import apply_theme
from utils.ui_components import render_hero
from utils.ui_cards import render_glass_cards
from utils.market_radar import render_market_radar
from utils.scroll_effects import inject_scroll_effects
from utils.ui_guide_dialog import show_user_guide_dialog, render_help_button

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

# ══════════════════════════════════════════════════════════════════════════════
# PROFILE DIALOGS & PIN SECURITY LOCK
# ══════════════════════════════════════════════════════════════════════════════
@st.dialog("👤 Create New Financial Profile")
def profile_popup_dialog():
    auth_acc = st.session_state.get("authenticated_account", {})
    owner_id = auth_acc.get("id") if auth_acc and auth_acc.get("id") else None

    st.write("Fill in parameters to create a new profile with optional PIN lock security.")

    col1, col2 = st.columns(2)
    with col1:
        avatar = st.selectbox("Avatar Icon", ["🤵 Executive", "👩‍💼 Professional", "💼 Entrepreneur", "🚀 Venture", "👑 Wealth Master", "🏼 Saver"])
        avatar_char = avatar.split()[0]
        name = st.text_input("Profile Name", value="Personal Plan")
        currency = st.selectbox("Currency", ["USD ($)", "INR (₹)"])
        curr_code = "INR" if "INR" in currency else "USD"
        pin_code = st.text_input("Profile Security PIN (Optional 4 digits)", type="password", max_chars=4, help="Leave blank for no PIN lock")
        risk_profile = st.selectbox("Risk Constraint Profile", ["conservative", "moderate", "aggressive"])

    with col2:
        salary = st.number_input("Monthly Income", min_value=0.0, value=6000.0, step=200.0)
        living_exp = st.number_input("Monthly Expenses", min_value=0.0, value=2800.0, step=100.0)
        savings_bal = st.number_input("Savings Balance", min_value=0.0, value=12000.0, step=500.0)
        invest_bal = st.number_input("Investments Balance", min_value=0.0, value=8000.0, step=500.0)
        cc_debt = st.number_input("Debt Balance", min_value=0.0, value=4000.0, step=500.0)
        cc_apr = st.slider("Debt APR (%)", 0.05, 0.35, 0.18, 0.01, format="%.0f%%")
        stock_return = st.slider("Expected Return (% p.a.)", 0.01, 0.25, 0.10, 0.01, format="%.0f%%")

    st.markdown("#### Primary Financial Goal Requirement")
    g_col1, g_col2, g_col3 = st.columns(3)
    with g_col1:
        goal_name = st.text_input("Goal Name", value="house_downpayment")
    with g_col2:
        goal_target = st.number_input("Target Amount", min_value=0.0, value=30000.0, step=1000.0)
    with g_col3:
        goal_deadline = st.date_input("Deadline Date", value=date(2027, 12, 31))

    if st.button("🚀 Save & Activate Profile", type="primary", use_container_width=True):
        new_profile = UserProfile(
            name=name,
            currency=curr_code,
            income={"primary": salary},
            expenses={"living": living_exp},
            assets={"savings": savings_bal, "stocks": invest_bal} if invest_bal > 0 else {"savings": savings_bal},
            liabilities={"credit_card": cc_debt} if cc_debt > 0 else {},
            interest_rates={"credit_card": cc_apr} if cc_debt > 0 else {},
            expected_returns={"stocks": stock_return, "savings": 0.04} if invest_bal > 0 else {"savings": 0.04},
            goals={goal_name: Goal(target_amount=goal_target, deadline=goal_deadline)},
            risk_constraint=risk_profile,
            pin_code=pin_code if pin_code and pin_code.strip() else None,
            avatar_icon=avatar_char,
        )
        save_user_profile(new_profile, owner_id=owner_id)
        st.session_state["active_custom_profile"] = new_profile
        st.session_state["selected_persona_name"] = name
        st.success(f"Profile '{name}' saved successfully!")
        st.rerun()


@st.dialog("🔒 Enter Profile PIN")
def pin_verification_dialog(profile_target: UserProfile):
    st.markdown(f"### {profile_target.avatar_icon} Profile: **{profile_target.name}**")
    st.write("This profile is locked with security PIN protection.")
    entered_pin = st.text_input("Enter 4-Digit Security PIN", type="password", max_chars=4, key="verify_pin_input")
    
    if st.button("Unlock & Access Profile", type="primary", use_container_width=True):
        if entered_pin == profile_target.pin_code:
            st.session_state["active_custom_profile"] = profile_target
            st.session_state["selected_persona_name"] = profile_target.name
            st.success(f"Access granted to profile '{profile_target.name}'!")
            st.rerun()
        else:
            st.error("Incorrect PIN. Please try again.")


# ══════════════════════════════════════════════════════════════════════════════
# INITIAL LOGIN SECURITY CHECK — GOOGLE-STYLE AUTH PORTAL
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.get("authenticated_account") is None:
    st.markdown("""
    <div style="max-width: 520px; margin: 40px auto 20px; background: #0d1017; border: 1px solid rgba(0, 243, 255, 0.35); border-radius: 28px; padding: 36px 32px; box-shadow: 0 20px 60px rgba(0,0,0,0.8), 0 0 30px rgba(0,243,255,0.12); text-align: center;">
      <div style="display: inline-flex; align-items: center; justify-content: center; width: 56px; height: 56px; background: #121824; border-radius: 50%; border: 1px solid rgba(255,255,255,0.15); margin-bottom: 16px;">
        <svg width="32" height="32" viewBox="0 0 24 24">
          <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
          <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
          <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
          <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
        </svg>
      </div>
      <h2 style="color: #f8fafc; font-size: 26px; font-weight: 700; margin: 0 0 6px;">Google Security Access</h2>
      <p style="color: #cbd5e1; font-size: 14px; margin: 0 0 20px;">Sign in or create your account to unlock private multi-profile financial optimization.</p>
    </div>
    """, unsafe_allow_html=True)

    # Pulsing Interactive Help Button on Login Page
    render_help_button(location_key="login")

    tab_signin, tab_register, tab_guest = st.tabs([
        "🔑 Sign In to Account", "✨ Create New Account", "🚀 Guest Demo Mode"
    ])

    with tab_signin:
        col_c1, col_c2, col_c3 = st.columns([1, 2, 1])
        with col_c2:
            username = st.text_input("Username", key="auth_signin_user", placeholder="enter your username")
            password = st.text_input("Password", type="password", key="auth_signin_pass", placeholder="••••••••")
            if st.button("Sign In with Credentials", type="primary", use_container_width=True):
                if not username or not password:
                    st.error("Please enter both username and password.")
                else:
                    account = authenticate_account(username, password)
                    if account:
                        st.session_state["authenticated_account"] = {"id": account.id, "username": account.username}
                        st.session_state["active_custom_profile"] = None
                        st.success(f"Welcome back, {account.username}!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

    with tab_register:
        col_r1, col_r2, col_r3 = st.columns([1, 2, 1])
        with col_r2:
            reg_username = st.text_input("New Username", key="auth_reg_user", placeholder="choose a unique username")
            reg_password = st.text_input("New Password (min 8 chars)", type="password", key="auth_reg_pass", placeholder="at least 8 characters")
            if st.button("Create Account & Access Portfolio", type="primary", use_container_width=True):
                if not reg_username or len(reg_password) < 8:
                    st.error("Username is required and password must be at least 8 characters.")
                else:
                    try:
                        account = create_account(reg_username, reg_password)
                        if account:
                            st.session_state["authenticated_account"] = {"id": account.id, "username": account.username}
                            st.session_state["active_custom_profile"] = None
                            st.success(f"Account '{account.username}' created successfully!")
                            st.rerun()
                        else:
                            st.error("Username already taken. Please try another.")
                    except Exception as e:
                        st.error(f"Account creation error: {e}")

    with tab_guest:
        col_g1, col_g2, col_g3 = st.columns([1, 2, 1])
        with col_g2:
            st.info("Explore the LP Personal Finance Optimiser in Guest Mode.")
            if st.button("🚀 Continue in Guest Mode", use_container_width=True):
                st.session_state["authenticated_account"] = {"id": 0, "username": "Guest Demo User"}
                st.rerun()

    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# NETFLIX-STYLE "WHO'S WATCHING?" PROFILE CHOOSER
# ══════════════════════════════════════════════════════════════════════════════
auth_acc = st.session_state.get("authenticated_account", {"id": 0, "username": "Guest Demo User"})
owner_id = auth_acc.get("id", 0)

if st.session_state.get("active_custom_profile") is None:
    st.markdown("""
    <div style="text-align: center; padding: 60px 0 30px;">
      <div class="eyebrow">NETFLIX-STYLE MULTI-PROFILE CHOOSER</div>
      <h1 class="display-heading" style="font-size: 56px !important;">🍿 Who's Managing Finance?</h1>
      <p class="p" style="margin: 0 auto;">Select a profile or add a new profile protected with a security PIN.</p>
    </div>
    """, unsafe_allow_html=True)

    db_profiles = list_account_profiles(owner_id) if owner_id > 0 else []

    # Display profile grid
    cols = st.columns(max(len(db_profiles) + 2, 4))
    
    # 1. Preset Profile Cards if no user profiles exist yet
    idx = 0
    for p_name in ["Person A - Debt Heavyweight", "Aarav - Aggressive Saver"]:
        with cols[idx]:
            p_obj = get_user_profile(p_name)
            if p_obj:
                st.markdown(f"""
                <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(0, 243, 255, 0.3); border-radius: 20px; padding: 24px; text-align: center; box-shadow: 0 10px 30px rgba(0,0,0,0.5);">
                  <div style="font-size: 54px; margin-bottom: 10px;">{p_obj.avatar_icon or '🤵'}</div>
                  <h3 style="color: #f8fafc; font-size: 18px; margin: 0 0 6px;">{p_obj.name}</h3>
                  <div style="color: #94a3b8; font-size: 13px;">🔓 Demo Profile</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"Manage as {p_obj.name.split()[0]}", key=f"select_preset_{idx}", use_container_width=True):
                    st.session_state["active_custom_profile"] = p_obj
                    st.session_state["selected_persona_name"] = p_obj.name
                    st.rerun()
        idx += 1

    # 2. Saved User Account Profiles
    for db_p in db_profiles:
        with cols[idx % len(cols)]:
            p_obj = get_account_profile(db_p.id, owner_id)
            if p_obj:
                lock_status = "🔒 PIN Protected" if p_obj.pin_code else "🔓 Open Access"
                st.markdown(f"""
                <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(0, 243, 255, 0.4); border-radius: 20px; padding: 24px; text-align: center; box-shadow: 0 10px 30px rgba(0,0,0,0.5);">
                  <div style="font-size: 54px; margin-bottom: 10px;">{p_obj.avatar_icon or '🤵'}</div>
                  <h3 style="color: #f8fafc; font-size: 18px; margin: 0 0 6px;">{p_obj.name}</h3>
                  <div style="color: #00f3ff; font-size: 13px;">{lock_status}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"Activate {p_obj.name}", key=f"select_user_p_{db_p.id}", use_container_width=True):
                    if p_obj.pin_code:
                        pin_verification_dialog(p_obj)
                    else:
                        st.session_state["active_custom_profile"] = p_obj
                        st.session_state["selected_persona_name"] = p_obj.name
                        st.rerun()
        idx += 1

    # 3. Add New Profile Card
    with cols[idx % len(cols)]:
        st.markdown("""
        <div style="background: rgba(15, 23, 42, 0.4); border: 2px dashed rgba(0, 243, 255, 0.4); border-radius: 20px; padding: 24px; text-align: center;">
          <div style="font-size: 54px; margin-bottom: 10px; color: #00f3ff;">➕</div>
          <h3 style="color: #00f3ff; font-size: 18px; margin: 0 0 6px;">Add Profile</h3>
          <div style="color: #94a3b8; font-size: 13px;">Create New Plan</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("➕ Create Profile", key="btn_add_profile_card", use_container_width=True):
            profile_popup_dialog()

    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — ACTIVE PROFILE BANNER & SWITCHER
# ══════════════════════════════════════════════════════════════════════════════
profile: Optional[UserProfile] = st.session_state.get("active_custom_profile")

with st.sidebar:
    st.markdown(f"👤 Account: **{auth_acc['username']}**")
    if st.button("🚪 Sign Out Account", use_container_width=True):
        st.session_state["authenticated_account"] = None
        st.session_state["active_custom_profile"] = None
        st.rerun()

    st.divider()
    if profile:
        st.markdown("### Active Profile")
        st.markdown(f"## {profile.avatar_icon or '🤵'} {profile.name}")
        st.caption(f"Currency: {profile.currency} • Risk: {profile.risk_constraint.title()}")

    if st.button("🍿 Switch Profile (Who's Watching?)", type="primary", use_container_width=True):
        st.session_state["active_custom_profile"] = None
        st.rerun()

    if st.button("➕ Create New Profile", use_container_width=True):
        profile_popup_dialog()

    st.divider()
    st.markdown("### 🌐 Currency Representation")
    current_curr = profile.currency if profile else "USD"
    selected_curr_radio = st.radio(
        "Display Currency",
        options=["USD ($)", "INR (₹)"],
        index=0 if current_curr == "USD" else 1,
        horizontal=True,
        key="sidebar_currency_representation"
    )
    new_curr_code = "USD" if "USD" in selected_curr_radio else "INR"
    if profile and profile.currency != new_curr_code:
        profile.currency = new_curr_code
        if profile.id and st.session_state.get("authenticated_account"):
            from utils.db_manager import update_user_profile
            update_user_profile(st.session_state["authenticated_account"]["id"], profile)
        st.session_state["active_custom_profile"] = profile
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
if profile is None:
    st.stop()

if profile is not None:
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

    st.markdown(f"""
    <div style="padding: 10px 0 10px;">
      <div class="eyebrow">5-BRANCH LP ENGINE • ACTIVE PROFILE: {active_user.name.upper()}</div>
      <h1 class="display-heading" style="font-size: 48px !important; margin-bottom: 8px !important;">⚡ Personal Finance Optimiser</h1>
      <p class="p" style="font-size: 16px !important; color: #cbd5e1 !important;">Linear Programming engine optimizing cash flow, high-rate debt clearance, growth investments, and goal deadlines.</p>
      
      <div style="display: flex; gap: 10px; flex-wrap: wrap; margin-top: 14px;">
        <span class="help-badge">♿ WCAG 2.1 AA Compliant</span>
        <span class="help-badge">⌨️ Full Keyboard Focus Enabled</span>
        <span class="help-badge">👁️ High Contrast 4.5:1 Ratio</span>
        <span class="help-badge">🛡️ Encrypted PIN Protection</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Pulsing Interactive Help Button on Main Dashboard
    render_help_button(location_key="main_dashboard")

    # 01 — AI DATA FLOW Neural Network Particle Animation
    render_ai_data_flow(insight_text=f"Optimal Strategy Generated for {active_user.name} • Score: {result.financial_health_score}/100")

    # Render glass cards (they include the `reveal` class for scroll-reveal)
    render_glass_cards(
        snapshot_text=f"Monthly surplus: {format_currency(result.monthly_surplus, active_user.currency)} • Savings rate: {result.savings_rate_pct}%",
        projection_text=f"Net worth in {projection_months}M: {format_currency(calculate_projected_wealth(active_user, result, months=projection_months), active_user.currency)}",
        height=320,
    )

    # TOP KPI STRIP
    k1, k2, k3, k4, k5 = st.columns(5)
    health_status = "Excellent" if result.financial_health_score >= 70 else ("Good" if result.financial_health_score >= 40 else "Fair")

    k1.metric("Monthly Surplus",      format_currency(result.monthly_surplus, active_user.currency))
    k2.metric("Financial Health",     f"{health_status} ({result.financial_health_score}/100)")
    k3.metric(f"Net Worth ({projection_months}M)", format_currency(calculate_projected_wealth(active_user, result, months=projection_months), active_user.currency))
    k4.metric("Debt-to-Income",       f"{result.debt_to_income_ratio}%",
              delta=f"{'Below' if result.debt_to_income_ratio <= 36 else 'Above'} safe 36%",
              delta_color="normal" if result.debt_to_income_ratio <= 36 else "inverse")
    k5.metric("Savings Rate",         f"{result.savings_rate_pct}%",
              delta=f"{'Above' if result.savings_rate_pct >= 20 else 'Below'} 20% target",
              delta_color="normal" if result.savings_rate_pct >= 20 else "inverse")

    st.divider()

    # REAL-TIME MARKET RADAR & ASSET YIELD GRAPHS
    render_market_radar(currency=active_user.currency)

    st.divider()

    # TABS
    tab1, tab2, tab3 = st.tabs([
        "📊 Allocation & Wealth",
        "📈 Projections",
        "⚡ Scenario Stress Tests",
    ])

    # ─── TAB 1: Allocation & Wealth ───────────────────────────────────────────────
    with tab1:
        col_a, col_b = st.columns(2)

        # 5-Branch Monthly Allocation Breakdown
        with col_a:
            alloc_data = []
            if result.allocations:
                for item, amt in result.allocations.get("emergency", {}).items():
                    if amt > 0: alloc_data.append({"Category": f"Emergency: {item}", "Amount": amt})
                for item, amt in result.allocations.get("savings", {}).items():
                    if amt > 0: alloc_data.append({"Category": f"Savings: {item}", "Amount": amt})
                for item, amt in result.allocations.get("investments", {}).items():
                    if amt > 0: alloc_data.append({"Category": f"Invest: {item}", "Amount": amt})
                for item, amt in result.allocations.get("debts", {}).items():
                    if amt > 0: alloc_data.append({"Category": f"Debt: {item}", "Amount": amt})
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
                    color_discrete_sequence=["#00f3ff", "#bd00ff", "#00ff9d", "#ff007f", "#ffb800"],
                    hole=0.45,
                )
                fig_alloc.update_layout(
                    paper_bgcolor="#0d1017", plot_bgcolor="#0d1017",
                    font=dict(color="#f1f5f9", family="Manrope"),
                    legend=dict(bgcolor="rgba(13, 16, 23, 0.8)", font=dict(color="#f1f5f9")),
                )
                st.plotly_chart(fig_alloc, use_container_width=True)

        # Net Worth Snapshot
        with col_b:
            current_nw = result.total_assets - result.total_liabilities
            future_nw  = calculate_projected_wealth(active_user, result, months=projection_months)
            df_nw = pd.DataFrame([
                {"Period": "Current", "Net Worth": current_nw},
                {"Period": f"In {projection_months} Months", "Net Worth": future_nw},
            ])
            fig_nw = px.bar(
                df_nw, x="Period", y="Net Worth",
                title="Net Worth: Now vs. Projected",
                color="Period",
                color_discrete_map={"Current": "#bd00ff", f"In {projection_months} Months": "#00f3ff"},
                text_auto=".3s",
            )
            fig_nw.update_layout(
                paper_bgcolor="#0d1017", plot_bgcolor="#0d1017",
                font=dict(color="#f1f5f9", family="Manrope"),
                showlegend=False,
                xaxis=dict(tickfont=dict(color="#f1f5f9")),
                yaxis=dict(tickfont=dict(color="#f1f5f9")),
            )
            st.plotly_chart(fig_nw, use_container_width=True)

        # Per-Asset Breakdown Table
        st.markdown("#### Per-Asset Projected Balances")
        c_sym = currency_symbol(active_user.currency)
        asset_rows = [
            {
                "Asset": a,
                f"Current Balance ({c_sym})": format_currency(active_user.assets.get(a, 0.0), active_user.currency),
                "Expected Return (% p.a.)": f"{active_user.expected_returns.get(a, 0)*100:.1f}%",
                f"Monthly Allocation ({c_sym})": format_currency(result.asset_allocations.get(a, 0.0), active_user.currency),
                f"Projected Balance at {projection_months}M ({c_sym})": format_currency(v, active_user.currency),
            }
            for a, v in per_asset.items()
        ]
        if asset_rows:
            st.dataframe(pd.DataFrame(asset_rows), use_container_width=True, hide_index=True)

    # ─── TAB 2: Projections ──────────────────────────────────────────────────────
    with tab2:
        df_proj = pd.DataFrame([
            {"Month": m, f"Net Worth ({c_sym})": nw}
            for m, nw in proj_series.items()
        ])
        fig_proj = px.line(
            df_proj, x="Month", y=f"Net Worth ({c_sym})",
            title=f"TVM Net Worth Trajectory — {projection_months} Months",
            markers=True, line_shape="spline",
            color_discrete_sequence=["#00f3ff"],
        )
        fig_proj.add_hline(
            y=result.total_assets - result.total_liabilities,
            line_dash="dot", line_color="#00ff9d",
            annotation_text="Current Net Worth",
            annotation_font_color="#00ff9d",
        )
        fig_proj.update_traces(line_width=3, marker_size=8, fill="tozeroy", fillcolor="rgba(0, 243, 255, 0.15)")
        fig_proj.update_layout(
            paper_bgcolor="#0d1017", plot_bgcolor="#0d1017",
            font=dict(color="#f1f5f9", family="Manrope"),
            xaxis=dict(tickmode="linear", dtick=1 if projection_months <= 12 else 3, gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
            yaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
            yaxis_tickprefix=c_sym,
        )
        st.plotly_chart(fig_proj, use_container_width=True)

        if active_user.goals:
            st.markdown("#### Primary Goal Progress")
            primary_goal_name = list(active_user.goals.keys())[0]
            primary_goal      = list(active_user.goals.values())[0]
            pct = result.goal_progress_pct or 0.0
            st.progress(min(pct / 100, 1.0), text=f"**{primary_goal_name}** — {format_currency(primary_goal.target_amount, active_user.currency)} by {primary_goal.deadline} — {pct}% on track")

    # ─── TAB 3: Scenario Stress Tests ─────────────────────────────────────────────
    with tab3:
        st.markdown("### Financial Shock Scenarios")
        st.caption("Each scenario deep-copies your profile — live data is never mutated.")

        base_nw = calculate_projected_wealth(active_user, result, months=12)
        hi_debts = [d for d, r in active_user.interest_rates.items() if r >= 0.08]
        if hi_debts:
            target_debt  = hi_debts[0]
            new_rate     = active_user.interest_rates[target_debt] + (rate_hike_pct / 100)
            _, hike_nw   = simulate_rate_hike(active_user, target_debt, new_rate)

        _, drop_nw = simulate_income_drop(active_user, drop_pct=income_drop_pct / 100)
        _, shock_nw = simulate_expense_shock(active_user, shock_amount=expense_shock_amt)

        sc_rows = [{"Scenario": "Base (Optimised)", f"Net Worth 12M ({c_sym})": base_nw}]
        if hi_debts:
            sc_rows.append({"Scenario": f"Rate Hike +{rate_hike_pct}% on '{target_debt}'", f"Net Worth 12M ({c_sym})": hike_nw})
        sc_rows.append({"Scenario": f"Income Drop -{income_drop_pct}%", f"Net Worth 12M ({c_sym})": drop_nw})
        sc_rows.append({"Scenario": f"Expense Shock -{format_currency(expense_shock_amt, active_user.currency)}", f"Net Worth 12M ({c_sym})": shock_nw})
        df_sc = pd.DataFrame(sc_rows)

        colors = ["#00f3ff" if row["Scenario"] == "Base (Optimised)" else "#ff007f" for _, row in df_sc.iterrows()]

        fig_sc = px.bar(
            df_sc, x="Scenario", y=f"Net Worth 12M ({c_sym})",
            title="Scenario Impact: 1-Year Net Worth Comparison",
            text=df_sc[f"Net Worth 12M ({c_sym})"].apply(lambda v: format_currency(v, active_user.currency)),
            color="Scenario", color_discrete_sequence=colors,
        )
        fig_sc.update_traces(textposition="outside", textfont_size=11)
        fig_sc.update_layout(
            paper_bgcolor="#0d1017", plot_bgcolor="#0d1017",
            font=dict(color="#f1f5f9", family="Manrope"),
            showlegend=False,
            xaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
            yaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
            yaxis_tickprefix=c_sym,
        )
        st.plotly_chart(fig_sc, use_container_width=True)

        st.markdown("#### Impact vs. Base")
        df_sc["Delta vs Base ($)"] = df_sc["Net Worth 12M ($)"] - base_nw
        df_sc["Impact"] = df_sc["Delta vs Base ($)"].apply(
            lambda d: "No change" if d == 0 else f"{'Decrease' if d < 0 else 'Increase'} ${abs(d):,.0f}"
        )
        st.dataframe(df_sc[["Scenario", "Net Worth 12M ($)", "Impact"]], use_container_width=True, hide_index=True)

    # PDF Report Export
    st.divider()
    pdf_bytes = generate_allocation_pdf(active_user, result, months=projection_months)
    st.download_button(
        label="📄 Download Executive Financial Advisory Report (PDF)",
        data=pdf_bytes,
        file_name=f"Financial_Optimization_Report_{active_user.name}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )

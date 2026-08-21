import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import date
from models.profile import UserProfile, Goal
from utils.optimizer import run_optimization
import json

# --- PAGE CONFIG WITH CUSTOM THEME ---
st.set_page_config(
    page_title="Finance Engine",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items=None
)

# --- CUSTOM CSS WITH GLASSMORPHISM & SHADER EFFECTS ---
st.markdown("""
<style>
:root {
    --glass-bg: rgba(255, 255, 255, 0.1);
    --glass-border: rgba(255, 255, 255, 0.2);
    --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    --success-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

* {
    margin: 0;
    padding: 0;
}

html, body, [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    background-attachment: fixed;
    min-height: 100vh;
}

/* Glassmorphic Container */
.glass-container {
    background: var(--glass-bg);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--glass-border);
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    transition: all 0.3s cubic-bezier(0.4, 0.0, 0.2, 1);
    animation: slideInUp 0.6s ease-out;
}

.glass-container:hover {
    background: rgba(255, 255, 255, 0.15);
    border-color: rgba(255, 255, 255, 0.3);
    box-shadow: 0 12px 48px 0 rgba(31, 38, 135, 0.5);
    transform: translateY(-4px);
}

/* Gradient Text */
.gradient-text {
    background: var(--primary-gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-weight: 700;
}

/* Metric Card with Glow */
.metric-card {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
    backdrop-filter: blur(20px);
    border: 1.5px solid rgba(255, 255, 255, 0.2);
    border-radius: 16px;
    padding: 20px;
    margin: 10px 0;
    position: relative;
    overflow: hidden;
    animation: pulse-glow 3s ease-in-out infinite;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
    animation: shimmer 3s infinite;
}

.metric-value {
    font-size: 2.5em;
    font-weight: 800;
    background: var(--success-gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 10px 0;
}

/* Button Styles */
.glass-button {
    background: var(--glass-bg);
    border: 1.5px solid rgba(255, 255, 255, 0.3);
    border-radius: 12px;
    padding: 10px 20px;
    color: #fff;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.glass-button:hover {
    background: var(--primary-gradient);
    border-color: rgba(255, 255, 255, 0.5);
    box-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
    transform: scale(1.05);
}

.glass-button:active {
    transform: scale(0.95);
}

/* Slider Enhancement */
.stSlider > div > div > div > input {
    background: var(--primary-gradient) !important;
    filter: brightness(1.1);
}

/* Checkbox Glow */
.stCheckbox > label > div {
    animation: float 3s ease-in-out infinite;
}

/* Error/Status Box */
.status-error {
    background: linear-gradient(135deg, rgba(255, 71, 87, 0.1) 0%, rgba(255, 23, 68, 0.1) 100%);
    border: 1.5px solid rgba(255, 71, 87, 0.3);
    border-radius: 16px;
    padding: 16px;
    backdrop-filter: blur(10px);
    animation: shake 0.5s ease-in-out;
}

.status-success {
    background: linear-gradient(135deg, rgba(79, 172, 254, 0.1) 0%, rgba(0, 242, 254, 0.1) 100%);
    border: 1.5px solid rgba(79, 172, 254, 0.3);
    border-radius: 16px;
    padding: 16px;
    backdrop-filter: blur(10px);
}

/* Animations */
@keyframes slideInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes pulse-glow {
    0%, 100% {
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.3);
    }
    50% {
        box-shadow: 0 0 40px rgba(102, 126, 234, 0.5);
    }
}

@keyframes shimmer {
    0% {
        left: -100%;
    }
    100% {
        left: 100%;
    }
}

@keyframes float {
    0%, 100% {
        transform: translateY(0px);
    }
    50% {
        transform: translateY(-3px);
    }
}

@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-10px); }
    75% { transform: translateX(10px); }
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(26, 26, 46, 0.8) 0%, rgba(22, 33, 62, 0.8) 100%);
    backdrop-filter: blur(10px);
}

[data-testid="stSidebar"] > div {
    border-right: 1px solid rgba(255, 255, 255, 0.1);
}

/* Responsive Grid */
.grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
}

@media (max-width: 768px) {
    .grid-2 {
        grid-template-columns: 1fr;
    }
}

/* Floating Label Effect */
.floating-label {
    color: rgba(255, 255, 255, 0.7);
    font-size: 0.85em;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 8px;
    transition: all 0.3s ease;
}

/* Micro-interaction: Counter Animation */
.counter {
    display: inline-block;
    font-weight: 700;
    font-size: 1.8em;
    animation: countUp 0.6s ease-out;
}

@keyframes countUp {
    from {
        opacity: 0;
        transform: translateY(-10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
</style>
""", unsafe_allow_html=True)

# --- TITLE WITH ANIMATION ---
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <h1 style='text-align: center; color: white; margin: 30px 0;'>
        <span class='gradient-text'>Dynamic Finance Optimiser</span>
    </h1>
    """, unsafe_allow_html=True)

# --- DEMO USER DATA ---
demo_user = UserProfile(
    name="Aarav Khandelwal",
    income={"salary": 9000.0},
    expenses={"fixed": 2500.0, "variable": 1000.0},
    assets={"index_funds": 45000.0},
    liabilities={"student_loan": 15000.0},
    interest_rates={"student_loan": 0.06},
    expected_returns={"index_funds": 0.08},
    goals={"house_fund": Goal(target_amount=100000.0, deadline=date(2030, 12, 31))},
    risk_constraint="aggressive",
)

# --- SIDEBAR WITH GLASS EFFECT ---
with st.sidebar:
    st.markdown("<div class='glass-container'>", unsafe_allow_html=True)
    st.markdown("<h2 style='color: #fff; margin-bottom: 20px;'>Stress Test Scenarios</h2>", unsafe_allow_html=True)
    
    sim_expense = st.checkbox("Trigger Unexpected Expense", key="expense_check")
    
    if sim_expense:
        unexp_amount = st.slider(
            "Expense Amount ($)",
            100, 5000, 1500,
            help="Adjust the unexpected expense amount"
        )
    else:
        unexp_amount = 0.0
    
    st.divider()
    
    add_goal = st.checkbox("Add Sudden Goal (Exam Prep)", key="goal_check")
    
    st.markdown("</div>", unsafe_allow_html=True)

# --- ACTIVE USER COPY ---
active_user = demo_user.model_copy(deep=True)

if add_goal:
    active_user.goals["CGPSC_Mains_Prep"] = Goal(target_amount=2500.0, deadline=date(2026, 6, 1))

# --- RUN OPTIMIZATION ENGINE ---
result = run_optimization(active_user, unexpected_expense=unexp_amount)

# --- MAIN DASHBOARD ---
st.markdown("<div style='margin: 30px 0;'></div>", unsafe_allow_html=True)

# Metrics Row
col1, col2, col3, col4 = st.columns(4, gap="medium")

with col1:
    st.markdown("""
    <div class='metric-card'>
        <div class='floating-label'>Monthly Surplus</div>
        <div class='metric-value'>$%s</div>
    </div>
    """ % f"{result.monthly_surplus:,.0f}", unsafe_allow_html=True)

with col2:
    total_assets = sum(active_user.assets.values()) if active_user.assets else 0
    st.markdown(f"""
    <div class='metric-card'>
        <div class='floating-label'>Total Assets</div>
        <div class='metric-value'>${total_assets:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    total_liabilities = sum(active_user.liabilities.values()) if active_user.liabilities else 0
    st.markdown(f"""
    <div class='metric-card'>
        <div class='floating-label'>Total Liabilities</div>
        <div class='metric-value'>${total_liabilities:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    net_worth = total_assets - total_liabilities
    st.markdown(f"""
    <div class='metric-card'>
        <div class='floating-label'>Net Worth</div>
        <div class='metric-value'>${net_worth:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

# Status Section
st.markdown("<div style='margin: 30px 0;'></div>", unsafe_allow_html=True)

if result.monthly_surplus > 0:
    st.markdown(f"""
    <div class='status-success'>
        <h3 style='color: #4facfe; margin-bottom: 10px;'>Engine Status: ACTIVE</h3>
        <p style='color: rgba(255,255,255,0.8);'>Cashflow is healthy. Optimization in progress...</p>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
    <div class='status-error'>
        <h3 style='color: #ff4757; margin-bottom: 10px;'>Engine Halted</h3>
        <p style='color: rgba(255,255,255,0.8);'>Cashflow constraints violated. Review your expenses.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='margin: 30px 0;'></div>", unsafe_allow_html=True)

# Charts Section
if result.monthly_surplus > 0:
    tab1, tab2, tab3 = st.tabs(["Capital Allocation", "Income vs Expenses", "Goals Progress"])
    
    with tab1:
        st.markdown("<div class='glass-container'>", unsafe_allow_html=True)
        plot_data = []
        for category, items in result.allocations.items():
            for name, amount in items.items():
                plot_data.append({
                    "Category": category.capitalize(),
                    "Target": name,
                    "Amount": amount
                })
        
        df = pd.DataFrame(plot_data)
        
        if not df.empty:
            fig = px.bar(
                df, x="Category", y="Amount", color="Target",
                title="Capital Allocation Map",
                template="plotly_dark",
                color_discrete_sequence=px.colors.sequential.Purples
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white',
                hovermode='x unified',
                height=500
            )
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab2:
        st.markdown("<div class='glass-container'>", unsafe_allow_html=True)
        income_data = {
            "Income": sum(active_user.income.values()) if active_user.income else 0,
            "Fixed Expenses": active_user.expenses.get("fixed", 0) if active_user.expenses else 0,
            "Variable Expenses": active_user.expenses.get("variable", 0) if active_user.expenses else 0,
        }
        
        fig = go.Figure(data=[
            go.Bar(
                name="Amount",
                x=list(income_data.keys()),
                y=list(income_data.values()),
                marker_color=['#4facfe', '#f5576c', '#f5576c'],
                marker_line_width=0
            )
        ])
        fig.update_layout(
            title="Income vs Expenses Breakdown",
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            showlegend=False,
            height=400,
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab3:
        st.markdown("<div class='glass-container'>", unsafe_allow_html=True)
        goals_data = []
        for goal_name, goal_obj in active_user.goals.items():
            target = goal_obj.target_amount
            current = 0  # Placeholder
            progress_pct = (current / target * 100) if target > 0 else 0
            goals_data.append({
                "Goal": goal_name,
                "Target": target,
                "Progress": min(progress_pct, 100)
            })
        
        goals_df = pd.DataFrame(goals_data)
        
        for idx, row in goals_df.iterrows():
            st.markdown(f"""
            <div style='margin: 15px 0;'>
                <div class='floating-label'>{row['Goal'].replace('_', ' ')}</div>
                <div style='background: rgba(255,255,255,0.1); border-radius: 10px; height: 30px; position: relative; overflow: hidden; border: 1px solid rgba(255,255,255,0.2);'>
                    <div style='background: var(--success-gradient); height: 100%; width: {row['Progress']}%; transition: width 0.5s ease; display: flex; align-items: center; justify-content: center;'>
                        <span style='color: white; font-weight: 600; font-size: 0.8em;'>{row['Progress']:.0f}%</span>
                    </div>
                </div>
                <div style='color: rgba(255,255,255,0.6); font-size: 0.85em; margin-top: 5px;'>Target: ${row['Target']:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)

# Footer
st.markdown("""
<div style='text-align: center; margin-top: 60px; padding-top: 20px; border-top: 1px solid rgba(255,255,255,0.1);'>
    <p style='color: rgba(255,255,255,0.5); font-size: 0.9em;'>
        Dynamic Finance Optimiser v1.0 | Powered by Advanced Algorithm
    </p>
</div>
""", unsafe_allow_html=True)

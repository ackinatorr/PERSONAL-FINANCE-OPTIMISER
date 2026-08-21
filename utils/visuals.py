import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import List
from models.engine import OptimizationResult


# ── Color palette ────────────────────────────────────────────────────────────
BG_COLOR = "#0f1117"
CARD_COLOR = "#1a1d2e"
ACCENT = "#7c3aed"
GREEN = "#10b981"
RED = "#ef4444"
YELLOW = "#f59e0b"
BLUE = "#3b82f6"
TEXT = "#e2e8f0"

BASE_LAYOUT = dict(
    paper_bgcolor=BG_COLOR,
    plot_bgcolor=CARD_COLOR,
    font=dict(family="Inter, sans-serif", color=TEXT),
    margin=dict(l=40, r=40, t=60, b=40),
    legend=dict(bgcolor=CARD_COLOR, bordercolor="#2d3748", borderwidth=1)
)


# ── Chart 1: Monthly Allocation Stacked Bar ──────────────────────────────────
def plot_allocations(results: List[OptimizationResult]):
    data = []
    for res in results:
        if res.monthly_surplus <= 0:
            continue
        if res.emergency_fund_contribution > 0:
            data.append({"Persona": res.user_name, "Category": "🛡 Emergency Fund",
                          "Amount": res.emergency_fund_contribution})
        for asset, amount in res.asset_allocations.items():
            data.append({"Persona": res.user_name, "Category": f"📈 {asset}", "Amount": amount})
        for debt, amount in res.debt_allocations.items():
            data.append({"Persona": res.user_name, "Category": f"💳 {debt} (debt)", "Amount": amount})

    df = pd.DataFrame(data)
    fig = px.bar(
        df, x="Persona", y="Amount", color="Category",
        title="💰 Monthly Surplus Optimization Breakdown by Persona",
        labels={"Amount": "Monthly Allocation ($)"},
        text_auto=".2s",
        color_discrete_sequence=px.colors.qualitative.Vivid,
    )
    fig.update_layout(barmode="stack", **BASE_LAYOUT)
    fig.update_traces(textfont_size=11)
    return fig


# ── Chart 2: Financial Health Score Gauge (per persona) ─────────────────────
def plot_health_scores(results: List[OptimizationResult]):
    fig = make_subplots(
        rows=1, cols=len(results),
        specs=[[{"type": "indicator"}] * len(results)],
        subplot_titles=[r.user_name.split(" - ")[0] for r in results]
    )
    for i, res in enumerate(results, start=1):
        score = res.financial_health_score
        color = GREEN if score >= 70 else (YELLOW if score >= 40 else RED)
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=score,
                title={"text": "Health Score", "font": {"size": 13, "color": TEXT}},
                number={"font": {"color": color, "size": 32}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": TEXT},
                    "bar": {"color": color, "thickness": 0.25},
                    "bgcolor": CARD_COLOR,
                    "bordercolor": "#2d3748",
                    "steps": [
                        {"range": [0, 40], "color": "#3b0a0a"},
                        {"range": [40, 70], "color": "#3b2f0a"},
                        {"range": [70, 100], "color": "#0a3b1a"},
                    ],
                    "threshold": {"line": {"color": color, "width": 3}, "thickness": 0.8, "value": score},
                },
            ),
            row=1, col=i,
        )
    fig.update_layout(title_text="🏥 Financial Health Scores", **BASE_LAYOUT)
    return fig


# ── Chart 3: Debt vs. Assets Net Worth Bar ──────────────────────────────────
def plot_net_worth(results: List[OptimizationResult]):
    df = pd.DataFrame([
        {"Persona": r.user_name.split(" - ")[0], "Type": "Total Assets", "Value": r.total_assets}
        for r in results
    ] + [
        {"Persona": r.user_name.split(" - ")[0], "Type": "Total Liabilities", "Value": -r.total_liabilities}
        for r in results
    ])
    fig = px.bar(
        df, x="Persona", y="Value", color="Type",
        title="⚖️ Net Worth Snapshot: Assets vs. Liabilities",
        color_discrete_map={"Total Assets": GREEN, "Total Liabilities": RED},
        text_auto=".3s",
    )
    fig.add_hline(y=0, line_dash="dash", line_color=TEXT, opacity=0.4)
    fig.update_layout(barmode="relative", **BASE_LAYOUT)
    return fig


# ── Chart 4: 12-Month Net Worth Trajectory (TVM Month-by-Month) ─────────────
def plot_projections(results: List[OptimizationResult]):
    data = []
    for res in results:
        persona_label = res.user_name.split(" - ")[0]
        for month, nw in res.projection_series.items():
            data.append({"Month": month, "Net Worth ($)": nw, "Persona": persona_label})

    df = pd.DataFrame(data)
    fig = px.line(
        df, x="Month", y="Net Worth ($)", color="Persona",
        title="📈 12-Month TVM Net Worth Trajectory (Compound Interest)",
        markers=True,
        line_shape="spline",
        color_discrete_sequence=[ACCENT, GREEN, BLUE],
    )
    fig.update_traces(line_width=3, marker_size=8)
    fig.add_vline(x=12, line_dash="dot", line_color=TEXT, opacity=0.3,
                  annotation_text="Month 12", annotation_font_color=TEXT)
    fig.update_layout(**BASE_LAYOUT,
                      xaxis=dict(tickmode="linear", dtick=1),
                      yaxis_tickprefix="$")
    return fig


# ── Chart 4b: Per-Asset Projected Balances (Stacked Bar) ────────────────────
def plot_asset_growth(results: List[OptimizationResult]):
    data = []
    for res in results:
        persona_label = res.user_name.split(" - ")[0]
        for asset, projected_val in res.per_asset_projections.items():
            current_val = 0.0
            # We can't access profile here, just show projected values
            data.append({
                "Persona": persona_label,
                "Asset": asset,
                "Projected Balance ($)": projected_val,
            })

    df = pd.DataFrame(data)
    fig = px.bar(
        df, x="Persona", y="Projected Balance ($)", color="Asset",
        title="🏦 Per-Asset Projected Balances After 12 Months (TVM)",
        text_auto=".3s",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig.update_layout(barmode="stack", **BASE_LAYOUT)
    return fig


# ── Chart 5: Savings Rate vs. DTI Bubble Chart ──────────────────────────────
def plot_risk_matrix(results: List[OptimizationResult]):
    df = pd.DataFrame([{
        "Persona": r.user_name.split(" - ")[0],
        "Savings Rate (%)": r.savings_rate_pct,
        "Debt-to-Income (%)": r.debt_to_income_ratio,
        "Health Score": r.financial_health_score,
        "Net Worth ($)": max(1, r.total_assets - r.total_liabilities),
    } for r in results])

    fig = px.scatter(
        df, x="Debt-to-Income (%)", y="Savings Rate (%)",
        size="Net Worth ($)", color="Health Score",
        text="Persona",
        title="🎯 Financial Risk Matrix: Savings Rate vs. DTI",
        color_continuous_scale=[[0, RED], [0.5, YELLOW], [1, GREEN]],
        size_max=60,
    )
    fig.add_vline(x=36, line_dash="dot", line_color=YELLOW,
                  annotation_text="DTI Danger Zone (36%)", annotation_font_color=YELLOW)
    fig.add_hline(y=20, line_dash="dot", line_color=GREEN,
                  annotation_text="Healthy Savings Rate (20%)", annotation_font_color=GREEN)
    fig.update_traces(textposition="top center", textfont=dict(color=TEXT, size=12))
    fig.update_layout(**BASE_LAYOUT)
    return fig


# ── Chart 6: Goal Progress Donut Charts ─────────────────────────────────────
def plot_goal_progress(results: List[OptimizationResult]):
    fig = make_subplots(
        rows=1, cols=len(results),
        specs=[[{"type": "domain"}] * len(results)],
        subplot_titles=[r.user_name.split(" - ")[0] for r in results]
    )
    for i, res in enumerate(results, start=1):
        pct = res.goal_progress_pct or 0
        fig.add_trace(
            go.Pie(
                values=[pct, max(0, 100 - pct)],
                labels=["Achieved", "Remaining"],
                name=res.user_name,
                hole=0.65,
                marker=dict(colors=[ACCENT, "#2d3748"]),
                textinfo="none",
            ),
            row=1, col=i,
        )
        fig.add_annotation(
            text=f"{pct}%",
            x=(i - 1) / len(results) + 0.5 / len(results),
            y=0.5, xref="paper", yref="paper",
            showarrow=False,
            font=dict(size=22, color=TEXT, family="Inter"),
        )
    fig.update_layout(
        title_text="🎯 12-Month Primary Goal Progress", **BASE_LAYOUT
    )
    return fig


# ── Master Dashboard ─────────────────────────────────────────────────────────
def show_dashboard(results: List[OptimizationResult], extra_figs: list = []):
    """Renders all interactive Plotly charts as an HTML dashboard and opens it."""
    import os

    charts = [
        plot_health_scores(results),
        plot_allocations(results),
        plot_net_worth(results),
        plot_projections(results),
        plot_asset_growth(results),
        plot_risk_matrix(results),
        plot_goal_progress(results),
    ]

    # Build full-page HTML with dark theme
    all_charts_html = "\n".join(
        f'<div class="chart-card">{fig.to_html(full_html=False, include_plotlyjs=False)}</div>'
        for fig in charts
    )
    scenario_html = ""
    if extra_figs:
        scenario_html = '<h2 class="section-title">⚡ Scenario Stress Tests</h2><div class="grid">'
        scenario_html += "\n".join(
            f'<div class="chart-card">{fig.to_html(full_html=False, include_plotlyjs=False)}</div>'
            for fig in extra_figs
        )
        scenario_html += "</div>"

    alerts_html = ""
    for res in results:
        if res.alerts:
            persona_alerts = "".join(f"<li>{a}</li>" for a in res.alerts)
            alerts_html += f"<div class='alert-box'><strong>{res.user_name}</strong><ul>{persona_alerts}</ul></div>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Personal Finance Optimiser — Dashboard</title>
<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet"/>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #0f1117; color: #e2e8f0;
    font-family: 'Inter', sans-serif; padding: 24px;
  }}
  header {{
    text-align: center; margin-bottom: 32px;
    background: linear-gradient(135deg, #7c3aed 0%, #3b82f6 100%);
    padding: 28px 20px; border-radius: 16px;
  }}
  header h1 {{ font-size: 2rem; font-weight: 700; letter-spacing: -0.5px; }}
  header p {{ font-size: 1rem; opacity: 0.85; margin-top: 6px; }}
  .grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(580px, 1fr));
    gap: 20px; margin-bottom: 28px;
  }}
  .chart-card {{
    background: #1a1d2e; border-radius: 14px; padding: 16px;
    border: 1px solid #2d3748;
    box-shadow: 0 4px 24px rgba(124,58,237,0.08);
  }}
  .alerts-section {{ margin-top: 8px; }}
  .alerts-section h2 {{ font-size: 1.2rem; margin-bottom: 14px; color: #f59e0b; }}
  .section-title {{
    font-size: 1.3rem; font-weight: 600; color: #a78bfa;
    margin: 28px 0 14px; padding-left: 4px;
    border-left: 4px solid #7c3aed; padding-left: 12px;
  }}
  .alert-box {{
    background: #1a1d2e; border-left: 4px solid #f59e0b;
    border-radius: 10px; padding: 14px 18px; margin-bottom: 12px;
    border: 1px solid #2d3748;
  }}
  .alert-box strong {{ color: #a78bfa; }}
  .alert-box ul {{ padding-left: 18px; margin-top: 6px; line-height: 1.8; font-size: 0.9rem; }}
  footer {{
    text-align: center; font-size: 0.8rem;
    opacity: 0.45; margin-top: 32px;
  }}
</style>
</head>
<body>
<header>
  <h1>Personal Finance Optimiser</h1>
  <p>AI-Powered Optimization Dashboard — Dynamic Allocation, TVM Projection & Scenario Stress Engine</p>
</header>
<div class="grid">
  {all_charts_html}
</div>
{scenario_html}
<div class="alerts-section">
  <h2>AI Alerts & Insights</h2>
  {alerts_html or '<p style="opacity:0.5">No critical alerts for any persona.</p>'}
</div>
<footer>Personal Finance Optimiser Engine · Built for Smart Wealth Management</footer>
</body>
</html>"""

    output_path = os.path.abspath("dashboard.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ Dashboard generated: {output_path}")
    import webbrowser
    webbrowser.open(f"file:///{output_path}")

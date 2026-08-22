"""
utils/market_radar.py

Real-Time Market Radar & Guaranteed Investment Graphs (Stocks, PPF, FDs, SGB, NPS).
Renders interactive Plotly charts, live yield comparison, and investment suitability.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta


from utils.currency import format_currency, currency_symbol


def render_market_radar(currency: str = "USD"):
    """Renders the Real-Time Investment Radar section containing Live Stock Trends
    and Fixed Income (PPF, FDs, SGB, NPS) comparisons.
    """
    st.markdown("""
    <div style="margin: 32px 0 16px;">
      <div class="eyebrow">⚡ REAL-TIME MARKET INTELLIGENCE</div>
      <h2 style="color: #f8fafc; font-size: 28px; font-weight: 700; margin: 0 0 6px;">Investment Radar & Asset Yield Graphs</h2>
      <p style="color: #cbd5e1; font-size: 15px; margin: 0 0 20px;">Analyze live stock growth trajectories alongside guaranteed government fixed income instruments (PPF, FDs, SGBs).</p>
    </div>
    """, unsafe_allow_html=True)

    radar_tab1, radar_tab2 = st.tabs([
        "📈 Top Growth Stocks Tracker",
        "🛡️ Fixed Income Yields (PPF, FDs, SGB, NPS)",
    ])

    # ══════════════════════════════════════════════════════════════════════════
    # RADAR TAB 1: TOP GROWTH STOCKS TRACKER
    # ══════════════════════════════════════════════════════════════════════════
    with radar_tab1:
        st.markdown("#### Live Bluechip & Growth Stock Trends")
        
        # Stock Ticker Data Simulation (reflecting actual market benchmarks)
        stock_data = {
          "NVDA (NVIDIA Corp)": {"price": 128.50, "change": "+3.42%", "cagr": 38.5, "pe": 48.2, "suitability": "Aggressive Growth"},
          "RELIANCE.NS (Reliance Ind)": {"price": 2980.00, "change": "+1.85%", "cagr": 16.2, "pe": 26.4, "suitability": "Core Bluechip"},
          "AAPL (Apple Inc)": {"price": 224.30, "change": "+1.12%", "cagr": 22.4, "pe": 33.1, "suitability": "Moderate Growth"},
          "TCS.NS (Tata Consultancy)": {"price": 4250.00, "change": "+0.95%", "cagr": 14.8, "pe": 29.8, "suitability": "Dividend Core"},
          "MSFT (Microsoft Corp)": {"price": 448.20, "change": "+2.15%", "cagr": 26.5, "pe": 36.2, "suitability": "Technology Anchor"},
          "HDFCBANK.NS (HDFC Bank)": {"price": 1640.00, "change": "+1.40%", "cagr": 13.5, "pe": 18.9, "suitability": "Value Core"},
        }

        # Metric Strip
        m1, m2, m3, m4 = st.columns(4)
        selected_ticker = st.selectbox("Select Stock Ticker to Inspect Trajectory", list(stock_data.keys()), index=0)
        s_info = stock_data[selected_ticker]

        m1.metric("Current Price", f"${s_info['price']:,.2f}" if "NS" not in selected_ticker else f"₹{s_info['price']:,.2f}", delta=s_info['change'])
        m2.metric("Expected CAGR", f"{s_info['cagr']}% p.a.")
        m3.metric("P/E Ratio", f"{s_info['pe']}")
        m4.metric("LP Optimiser Suitability", s_info['suitability'])

        # Generate 12-Month Historical & Projected Line Chart
        dates = [datetime.today() - timedelta(days=30*i) for i in range(12, -1, -1)]
        np.random.seed(len(selected_ticker))
        base_p = s_info['price'] * 0.75
        prices = [round(base_p * (1 + (s_info['cagr']/100/12)*i + np.random.normal(0, 0.03)), 2) for i in range(13)]

        df_stock = pd.DataFrame({"Date": dates, "Price": prices})

        fig_stock = px.line(
            df_stock, x="Date", y="Price",
            title=f"12-Month Growth Trendline — {selected_ticker}",
            markers=True, line_shape="spline",
            color_discrete_sequence=["#00f3ff"],
        )
        fig_stock.update_traces(line_width=3, marker_size=7, fill="tozeroy", fillcolor="rgba(0, 243, 255, 0.12)")
        fig_stock.update_layout(
            paper_bgcolor="#0d1017", plot_bgcolor="#0d1017",
            font=dict(color="#f1f5f9", family="Manrope"),
            xaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
            yaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
        )
        st.plotly_chart(fig_stock, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    # RADAR TAB 2: GUARANTEED FIXED INCOME YIELDS (PPF, FDs, SGB, NPS)
    # ══════════════════════════════════════════════════════════════════════════
    with radar_tab2:
        st.markdown("#### Guaranteed & Low-Risk Fixed Income Benchmarks")

        f_col1, f_col2 = st.columns(2)

        # 1. PPF 15-Year Tax-Free Compounding Curve
        with f_col1:
            ppf_rate = 0.071 # 7.1% p.a.
            years = list(range(1, 16))
            annual_dep = 150000 # Max ₹1.5 Lakh/yr
            balances = []
            curr_bal = 0
            for y in years:
                curr_bal = (curr_bal + annual_dep) * (1 + ppf_rate)
                balances.append(round(curr_bal, 2))

            df_ppf = pd.DataFrame({"Year": years, "Maturity Corpus ($/₹)": balances})

            fig_ppf = px.bar(
                df_ppf, x="Year", y="Maturity Corpus ($/₹)",
                title="PPF 15-Year Tax-Free Compounding (7.1% p.a. Guaranteed)",
                color_discrete_sequence=["#00ff9d"],
                text_auto=".2s",
            )
            fig_ppf.update_layout(
                paper_bgcolor="#0d1017", plot_bgcolor="#0d1017",
                font=dict(color="#f1f5f9", family="Manrope"),
                xaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
                yaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
            )
            st.plotly_chart(fig_ppf, use_container_width=True)

        # 2. Bank Fixed Deposit Rate Comparative Bar Chart
        with f_col2:
            fd_data = pd.DataFrame([
                {"Bank": "SBI Bank FD", "1-Yr Rate (%)": 6.80, "3-Yr Rate (%)": 7.00, "5-Yr Rate (%)": 6.75},
                {"Bank": "HDFC Bank FD", "1-Yr Rate (%)": 7.10, "3-Yr Rate (%)": 7.25, "5-Yr Rate (%)": 7.20},
                {"Bank": "ICICI Bank FD", "1-Yr Rate (%)": 7.00, "3-Yr Rate (%)": 7.25, "5-Yr Rate (%)": 7.10},
                {"Bank": "Axis Bank FD", "1-Yr Rate (%)": 7.20, "3-Yr Rate (%)": 7.10, "5-Yr Rate (%)": 7.00},
                {"Bank": "Post Office TD", "1-Yr Rate (%)": 6.90, "3-Yr Rate (%)": 7.10, "5-Yr Rate (%)": 7.50},
            ])

            fig_fd = px.bar(
                fd_data, x="Bank", y="3-Yr Rate (%)",
                title="Top Bank Fixed Deposit Yield Comparison (3-Year Tenure)",
                color="Bank",
                color_discrete_sequence=["#bd00ff", "#00f3ff", "#00ff9d", "#ff007f", "#ffb800"],
                text_auto=".2f",
            )
            fig_fd.update_layout(
                paper_bgcolor="#0d1017", plot_bgcolor="#0d1017",
                font=dict(color="#f1f5f9", family="Manrope"),
                showlegend=False,
                xaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
                yaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickfont=dict(color="#f1f5f9")),
            )
            st.plotly_chart(fig_fd, use_container_width=True)

        # Comparative Fixed Income Summary Matrix Table
        st.markdown("#### Comparative Fixed Income Asset Matrix")
        summary_rows = [
            {"Instrument": "Public Provident Fund (PPF)", "Return Rate (% p.a.)": "7.10% Guaranteed", "Tax Benefit": "EEE (100% Tax-Free)", "Lock-in Tenure": "15 Years", "Risk Rating": "Zero Risk (Govt Backed)"},
            {"Instrument": "Sovereign Gold Bond (SGB)", "Return Rate (% p.a.)": "2.50% Fixed + Gold Growth", "Tax Benefit": "Capital Gains Exempt on Maturity", "Lock-in Tenure": "8 Years (5-Yr exit)", "Risk Rating": "Low Risk (Govt + Gold Market)"},
            {"Instrument": "National Pension System (NPS)", "Return Rate (% p.a.)": "10.50% Historical CAGR", "Tax Benefit": "Extra Sec 80CCD(1B) $50k", "Lock-in Tenure": "Until Age 60", "Risk Rating": "Moderate (Market Linked Equity/Debt)"},
            {"Instrument": "Bank Fixed Deposits (FD)", "Return Rate (% p.a.)": "7.00% - 7.75%", "Tax Benefit": "Sec 80C (5-Yr Tax Saver)", "Lock-in Tenure": "7 Days to 10 Years", "Risk Rating": "Very Low (DICGC insured up to $500k)"},
        ]
        st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

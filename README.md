# ⚡ Personal Finance Optimiser

<div align="center">

### *Strategic Portfolio Intelligence & 5-Branch Linear Programming Engine*

[![Streamlit App](https://img.shields.io/badge/Streamlit-1.42+-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](https://streamlit.io)
[![Python Version](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Optimization Engine](https://img.shields.io/badge/LP%20Engine-PuLP%205--Branch-00F3FF?style=for-the-badge)](https://coin-or.github.io/pulp/)
[![Plotly Charts](https://img.shields.io/badge/Visuals-Plotly%20Interactive-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)
[![Accessibility](https://img.shields.io/badge/Accessibility-WCAG%202.1%20AA-00FF9D?style=for-the-badge)](https://www.w3.org/WAI/standards-guidelines/wcag/)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)

[**Explore Live App**](http://localhost:8501) &nbsp;|&nbsp; [**User Journey Gallery**](#-user-journey-ui-gallery) &nbsp;|&nbsp; [**Key Features**](#-key-features--capabilities) &nbsp;|&nbsp; [**LP Formulation**](#-mathematical-lp-formulation) &nbsp;|&nbsp; [**Quickstart**](#-quickstart-guide)

</div>

---

## 📌 Executive Summary

**Personal Finance Optimiser** is an AI-driven, multi-profile portfolio optimization platform designed to transform personal money management from guesswork into **mathematical certainty**. 

By leveraging **5-Branch Linear Programming (LP)** via `PuLP`, the engine analyzes cash flow, emergency reserve mandates, high-APR debt avalanche priorities, compound growth investments, and target goal deadlines to maximize long-term net worth while preserving liquidity.

---

## 📸 User Journey UI Gallery

### Step 1: ➕ Create New Financial Profile — Parameter Setup (Avatar, Income, Savings, Expenses & PIN Security)
![Create New Profile Modal Parameter Setup](docs/screenshots/01_create_profile_top.jpg)

---

### Step 2: 🎯 Risk Profile, Debt APR & Primary Goal Requirement Setup
![Create New Profile Modal Risk Profile and Goal Setup](docs/screenshots/02_create_profile_bottom.jpg)

---

### Step 3: ⚡ Main Dashboard & 01 — AI Data Flow Neural Network Particle Canvas
![Main Dashboard and AI Data Flow Particle Canvas](docs/screenshots/03_dashboard_ai_canvas.jpg)

---

### Step 4: 💳 Glassmorphism Portfolio Cards & Active Profile Controls
![Main Dashboard Glassmorphism Cards](docs/screenshots/04_dashboard_glass_cards.jpg)

---

### Step 5: 📈 Real-Time Market Radar & Live Growth Stock Intelligence
![Real Time Market Radar Growth Stock Intelligence](docs/screenshots/06_market_radar.jpg)

---

### Step 6: 📊 5-Branch Monthly Surplus Allocation Pie Chart & Net Worth Now vs. Projected
![5-Branch Monthly Surplus Allocation Pie Chart and Net Worth](docs/screenshots/07_allocation_pie.jpg)

---

### Step 7: 📈 Net Worth Trajectory Comparison
![Net Worth Trajectory Comparison](docs/screenshots/08_net_worth_comparison.jpg)

---

### Step 8: 📄 Per-Asset Projected Balances Table & Executive Financial Advisory Report PDF Download
![Per Asset Projected Balances Table and Executive Advisory Report PDF Download Button](docs/screenshots/09_per_asset_balances_pdf.jpg)

---

## ✨ Key Features & Capabilities

### 1. 🍿 Netflix-Style "Who's Managing Finance?" Multi-Profile Chooser
- **Custom Avatars & Personas**: Switch seamlessly between financial profiles (`Person A - Debt Heavyweight`, `Person B - Volatile Freelancer`, `Aarav - Aggressive Saver`) or create custom user profiles.
- **🔒 Security PIN Protection**: Lock sensitive financial profiles with a 4-digit PIN verified via `@st.dialog("🔒 Enter Profile PIN")`.
- **Isolated Multi-Account Databases**: PBKDF2-HMAC-SHA256 password hashing with user profile isolation in SQLite3.

### 2. 🔑 Google Security Access Portal
- **Material Security UI**: Single sign-on card interface with Google branding accents, floating contrast inputs, and instant account registration / guest demo access.

### 3. 📈 Real-Time Investment Radar & Market Yield Graphs
- **Growth Stock Tracker**: Interactive Plotly line charts monitoring top bluechips (`NVDA`, `AAPL`, `RELIANCE.NS`, `TCS.NS`, `MSFT`, `HDFCBANK.NS`) with live ticker metrics, P/E ratios, and LP suitability tags.
- **Guaranteed Fixed Income Benchmark**:
  - **Public Provident Fund (PPF)**: 15-Year tax-free compounding curve chart (7.10% p.a. guaranteed).
  - **Bank Fixed Deposits (FD)**: Comparative yield bar chart across top banks (SBI, HDFC, ICICI, Axis, Post Office TD).
  - **Sovereign Gold Bonds (SGB) & NPS**: Multi-asset return matrix.

### 4. ⚡ 5-Branch LP Portfolio Optimization Engine
- Mathematically allocates monthly surplus across 5 financial branches:
  1. 🛡️ **Emergency Reserve**: 3–6 month safety buffer.
  2. ⚡ **High-APR Debt Avalanche**: Accelerated payoff of high-interest credit cards and loans.
  3. 📈 **Wealth Accumulation**: Growth stock index funds and compound assets.
  4. 🏦 **Guaranteed Savings**: Stable liquid reserves.
  5. 🎯 **Goal Clearance**: Target amount allocation for deadlines.

### 5. ✨ 01 — AI Data Flow Neural Network Animation
- HTML5 Canvas particle stream visualization showing financial data points flowing through interconnected neural nodes to synthesize portfolio strategy scores.

### 6. 📊 TVM Wealth Projections & Stress Testing
- Time Value of Money (TVM) multi-period projections with interactive sliders.
- **Financial Shock Scenarios**: Rate hikes (+1%–15%), income slashes (-5%–50%), and expense shocks ($100–$5,000).

### 7. 📄 Executive Advisory PDF Exporter
- One-click FPDF report generator outputting executive advisory summaries, 5-branch breakdown tables, and health scores.

### 8. ♿ WCAG 2.1 AA Accessibility & Stylish Typography
- High-contrast **Outfit** & **Plus Jakarta Sans** Google Fonts.
- Glowing cyan focus rings (`outline: 3px solid #00f3ff`) for 100% keyboard navigation accessibility (`Tab` / `Enter`).

---

## 📐 Mathematical LP Formulation

The core optimization problem is modeled as a **Linear Program (LP)**:

$$\max Z = \sum_{a \in \text{Assets}} (w_a \cdot r_a \cdot A_a) - \sum_{d \in \text{Debts}} (w_d \cdot i_d \cdot D_d) + \alpha \cdot E$$

### Subject to Constraints:
1. **Cash Flow Constraint**:
   $$\sum A_a + \sum D_d + E \le \text{Monthly Surplus}$$

2. **Emergency Reserve Mandate**:
   $$E_{\text{total}} + E \ge \text{Target Emergency Buffer}$$

3. **Debt Repayment Capacity**:
   $$D_d \ge \text{Minimum Payment}_d \quad \forall d \in \text{Debts}$$

4. **Risk Budget Constraint**:
   $$\sum_{a \in \text{High Risk}} A_a \le \text{Max Risk Ratio} \cdot \sum A_a$$

---

## 🚀 Quickstart Guide

### 1. Clone the Repository
```bash
git clone https://github.com/ackinatorr/PERSONAL-FINANCE-OPTIMISER.git
cd PERSONAL-FINANCE-OPTIMISER
```

### 2. Set Up Virtual Environment & Install Dependencies
```bash
# Create Virtual Environment
python -m venv venv

# Activate Virtual Environment (Windows)
.\venv\Scripts\activate

# Activate Virtual Environment (macOS/Linux)
source venv/bin/activate

# Install Requirements
pip install -r requirements.txt
```

### 3. Launch the Application
```bash
streamlit run app.py
```

Open your browser at **`http://localhost:8501`**.

---

## 📂 Project Architecture

```
finance_optimiser/
├── app.py                     # Main Streamlit Application & Routing Engine
├── requirements.txt           # Dependency Manifest (Streamlit, PuLP, Plotly, FPDF)
├── README.md                  # Comprehensive Documentation & UI Gallery
├── data/
│   └── mock_personas.json     # Preset Financial Profiles (Person A, Person B, Aarav)
├── docs/
│   └── screenshots/           # Gallery of Sequential Screenshots
├── models/
│   ├── database.py            # SQLite Database Schemas (AccountDB, UserProfileDB)
│   ├── engine.py              # OptimizationResult Data Classes
│   ├── profile.py             # UserProfile Pydantic Data Model
│   └── projection.py          # Time Value of Money (TVM) Trajectory Calculations
└── utils/
    ├── ai_data_flow.py        # 01 — AI Data Flow Particle Canvas Component
    ├── currency.py            # Currency Formatter Utilities
    ├── db_manager.py          # SQLite Operations & Account Authentication
    ├── market_radar.py        # Real-Time Stock Tracker & Fixed Income Yield Graphs
    ├── optimizer.py           # PuLP 5-Branch Linear Programming Engine
    ├── pdf_generator.py       # FPDF Advisory Report Exporter
    ├── scenarios.py           # Financial Shock Scenario Stress Testing Engine
    ├── scroll_effects.py      # Scroll Reveal Effects & Animation Hooks
    ├── ui_cards.py            # Glassmorphism Cards Renderer
    ├── ui_components.py       # Hero Section Component
    └── ui_theme.py            # Global Design Tokens & WCAG 2.1 AA CSS System
```

---

## 📄 License
Distributed under the **MIT License**. See `LICENSE` for details.

---

<div align="center">
Developed with ❤️ for calm financial conviction & mathematical wealth optimization.
</div>

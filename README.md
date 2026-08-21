# ⚡ Personal Finance Optimiser

[![Streamlit](https://img.shields.io/badge/Streamlit-1.42+-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](https://streamlit.io)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![PuLP LP Engine](https://img.shields.io/badge/Optimization-PuLP%205--Branch%20LP-00F3FF?style=for-the-badge)](https://coin-or.github.io/pulp/)
[![Accessibility](https://img.shields.io/badge/Accessibility-WCAG%202.1%20AA-green?style=for-the-badge)](https://www.w3.org/WAI/standards-guidelines/wcag/)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)

An **AI-driven Linear Programming (LP) Personal Finance & Portfolio Optimization Platform** crafted with an editorial dark glassmorphic interface, real-time market intelligence, Netflix-style multi-profile management, 4-digit PIN security, and executive PDF reporting.

---

## 🖼️ Complete UI Screenshots Showcase

### 1. 🔑 Initial Google Security Access Portal
![Google Security Access Portal](docs/screenshots/01_auth_portal.png)

---

### 2. 🍿 Netflix-Style "Who's Managing Finance?" Multi-Profile Chooser
![Who's Managing Finance Profile Chooser](docs/screenshots/02_whos_managing_finance.png)

---

### 3. 🔒 Profile PIN Security Lock Dialog
![Profile Security PIN Dialog Modal](docs/screenshots/03_pin_security_dialog.png)

---

### 4. ➕ Create New Financial Profile Modal (Income, Expenses, PIN & Goals)
![Create New Profile Modal Top](docs/screenshots/create_profile_modal_top.jpg)
![Create New Profile Modal Goal Requirements](docs/screenshots/create_profile_modal_bottom.jpg)

---

### 5. ⚡ Main Dashboard & 01 — AI Data Flow Particle Canvas
![Main Dashboard and AI Data Flow Particle Canvas](docs/screenshots/ai_data_flow_canvas.jpg)

---

### 6. 💳 Glassmorphism Portfolio Cards & Active Profile Controls
![Main Dashboard Glass Cards](docs/screenshots/main_dashboard_glass_cards.jpg)

---

### 7. 📈 Real-Time Market Radar & Asset Yield Graphs
![Real Time Stock Market Radar](docs/screenshots/market_radar.jpg)

---

### 8. 📊 5-Branch Surplus Allocation Pie Chart & Net Worth Trajectory
![5-Branch Allocation Pie Chart and Net Worth](docs/screenshots/allocation_wealth_pie.jpg)

---

### 9. 📈 Net Worth: Current vs. Projected Bar Chart
![Net Worth Now vs Projected Trajectory](docs/screenshots/net_worth_comparison.jpg)

---

### 10. 💰 Per-Asset Projected Balances Table
![Per Asset Projected Balances Table](docs/screenshots/per_asset_balances.png)

---

### 11. 📄 Executive Financial Advisory Report PDF Download
![Download Executive Financial Advisory Report PDF Button](docs/screenshots/pdf_report_download.jpg)

---

## 🌟 Key Platform Features

### 1. 🍿 Netflix-Style "Who's Managing Finance?" Multi-Profile Chooser
- **Custom Avatars & Personas**: Choose from preset financial profiles (`Person A - Debt Heavyweight`, `Person B - Volatile Freelancer`, `Aarav - Aggressive Saver`) or create custom user profiles.
- **🔒 Security PIN Protection**: Lock sensitive financial profiles with a 4-digit PIN verified via an interactive dialog modal.
- **Multi-Account SQLite Storage**: PBKDF2-HMAC-SHA256 password hashing and isolated account databases.

### 2. 🔑 Google Security Access Portal
- **Material Security UI**: Single sign-on card interface with Google branding accents, floating contrast inputs, and instant account registration / guest demo access.

### 3. 📈 Real-Time Investment Radar & Market Yield Graphs
- **Growth Stock Tracker**: Interactive trendline chart monitoring top bluechips (`NVDA`, `AAPL`, `RELIANCE.NS`, `TCS.NS`, `MSFT`, `HDFCBANK.NS`) with live ticker metrics, P/E ratios, and LP suitability tags.
- **Guaranteed Fixed Income Benchmark**:
  - **PPF (Public Provident Fund)**: 15-Year tax-free compounding curve chart (7.10% p.a.).
  - **Bank Fixed Deposits (FD)**: Comparative yield bar chart across top banks (SBI, HDFC, ICICI, Axis, Post Office).
  - **Sovereign Gold Bonds (SGB) & NPS**: Multi-asset return matrix.

### 4. ⚡ 5-Branch LP Portfolio Optimization Engine
- Powered by `PuLP` linear programming to mathematically allocate surplus cash across 5 financial branches:
  1. **Emergency Reserves**: Guaranteed 3–6 month safety buffer.
  2. **High-APR Debt Avalanche**: Clearance of high-interest credit card & personal loans.
  3. **Wealth Accumulation**: Growth stock index funds and compound assets.
  4. **Guaranteed Savings**: Stable liquidity reserves.
  5. **Goal Target Clearance**: Time-bound deadlines.

### 5. ✨ 01 — AI Data Flow Neural Network Animation
- Custom Canvas HTML5 animation showing financial data particles flowing through interconnected neural nodes to synthesize portfolio strategy scores.

### 6. 📊 TVM Wealth Projections & Stress Testing
- Time Value of Money (TVM) multi-period projections with interactive sliders.
- **Financial Shock Scenarios**: Rate hikes (+1%–15%), income slashes (-5%–50%), and expense shocks ($100–$5,000).

### 7. 📄 Executive PDF Advisory Report Generator
- One-click FPDF report generator outputting executive advisory summaries, 5-branch breakdown tables, and health scores.

### 8. ♿ WCAG 2.1 AA Accessibility & Stylish Typography
- High-contrast **Outfit** & **Plus Jakarta Sans** Google Fonts.
- Glowing cyan focus rings (`outline: 3px solid #00f3ff`) for 100% keyboard navigation accessibility (`Tab` / `Enter`).

---

## 🚀 Local Installation & Setup Guide

### Prerequisites
- **Python 3.10+**
- **Git**

### Step 1: Clone the Repository
```bash
git clone https://github.com/ackinatorr/PERSONAL-FINANCE-OPTIMISER.git
cd PERSONAL-FINANCE-OPTIMISER
```

### Step 2: Create a Virtual Environment
```bash
# On Windows
python -m venv venv
.\venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Streamlit Application
```bash
streamlit run app.py
```

Access the application live in your web browser at **`http://localhost:8501`**.

---

## 📂 Project Architecture

```
finance_optimiser/
├── app.py                     # Main Streamlit Application & Routing Engine
├── requirements.txt           # Dependency Manifest (Streamlit, PuLP, Plotly, FPDF)
├── README.md                  # Comprehensive Documentation & Screenshots Showcase
├── data/
│   └── mock_personas.json     # Preset Financial Personas (Person A, Person B, Aarav)
├── docs/
│   └── screenshots/           # Gallery of High-Resolution UI Screenshots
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
This project is licensed under the [MIT License](LICENSE).

---

Developed with ❤️ for calm financial conviction & mathematical wealth optimization.

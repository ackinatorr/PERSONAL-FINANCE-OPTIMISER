"""
utils/ui_guide_dialog.py

Interactive User Guide Dialog Modal & Pulsing Help Button.
Renders step-by-step visual walk-throughs with animated demonstrations.
"""

import streamlit as st


@st.dialog("📖 Interactive User Guide & Platform Walkthrough")
def show_user_guide_dialog():
    """Renders the step-by-step interactive guide dialog explaining how to operate
    the site, register accounts, create PIN-protected profiles, and optimize portfolios.
    """
    st.markdown("""
    <div style="text-align: center; margin-bottom: 20px;">
      <div class="eyebrow">STEP-BY-STEP PLATFORM GUIDE</div>
      <h2 style="color: #f8fafc; font-size: 24px; font-weight: 800; margin: 0 0 6px;">How to Operate Personal Finance Optimiser</h2>
      <p style="color: #cbd5e1; font-size: 14px;">Master 5-Branch LP portfolio optimization, multi-profile management, and PIN security.</p>
    </div>
    """, unsafe_allow_html=True)

    g_tab1, g_tab2, g_tab3, g_tab4 = st.tabs([
        "1. 🔑 Auth & Login",
        "2. 🍿 Netflix Profiles & PIN",
        "3. ➕ Create New Profile",
        "4. ⚡ LP Solver & PDF Report",
    ])

    # ── TAB 1: Auth & Login ───────────────────────────────────────────────────
    with g_tab1:
        st.markdown("#### 1. Account Access & Single Sign-On")
        st.markdown("""
        - **Sign In to Account**: Enter your unique username and password on the **Google Security Access Portal**.
        - **Create New Account**: Register a new secure account space with instant PBKDF2-HMAC-SHA256 password hashing.
        - **🚀 Guest Mode**: Instantly explore the platform without creating an account using pre-configured persona profiles.
        """)

        # Animated Visual Guide Demo (SVG/HTML5 Canvas)
        st.markdown("""
        <div style="background: #0d1017; border: 1.5px solid rgba(0, 243, 255, 0.4); border-radius: 16px; padding: 20px; text-align: center; margin: 15px 0;">
          <svg width="100%" height="160" viewBox="0 0 400 160" style="max-width: 400px;">
            <rect x="100" y="20" width="200" height="120" rx="16" fill="#121824" stroke="#00f3ff" stroke-width="2"/>
            <circle cx="200" cy="50" r="16" fill="#00f3ff" opacity="0.2"/>
            <text x="200" y="55" fill="#00f3ff" font-family="sans-serif" font-size="14" text-anchor="middle" font-weight="bold">🔒 GOOGLE AUTH</text>
            <rect x="130" y="75" width="140" height="18" rx="6" fill="#0d1017" stroke="#cbd5e1" stroke-width="1"/>
            <text x="140" y="88" fill="#94a3b8" font-family="sans-serif" font-size="10">username...</text>
            <rect x="130" y="102" width="140" height="22" rx="8" fill="#00f3ff"/>
            <text x="200" y="117" fill="#08090d" font-family="sans-serif" font-size="11" text-anchor="middle" font-weight="bold">Sign In & Continue ▶</text>
          </svg>
          <div style="color: #00f3ff; font-size: 13px; font-weight: 600; margin-top: 8px;">Step 1 Demo: Secure Login Portal</div>
        </div>
        """, unsafe_allow_html=True)

    # ── TAB 2: Netflix Profiles & PIN ──────────────────────────────────────────
    with g_tab2:
        st.markdown("#### 2. Who's Managing Finance & 4-Digit PIN Lock")
        st.markdown("""
        - **Profile Grid**: Select from your saved financial plans (`Person A`, `Aarav - Aggressive Saver`, or custom profiles).
        - **🔒 4-Digit Security PIN**: If a profile is locked with a security PIN, clicking its card opens a popup dialog requiring verification before granting access.
        - **Sidebar Switcher**: Switch profiles anytime using the **🍿 Switch Profile (Who's Watching?)** button in the sidebar.
        """)

        st.markdown("""
        <div style="background: #0d1017; border: 1.5px solid rgba(192, 132, 252, 0.4); border-radius: 16px; padding: 20px; text-align: center; margin: 15px 0;">
          <svg width="100%" height="160" viewBox="0 0 400 160" style="max-width: 400px;">
            <!-- Profile Card 1 -->
            <rect x="40" y="30" width="100" height="100" rx="14" fill="#121824" stroke="#00f3ff" stroke-width="1.5"/>
            <text x="90" y="65" font-size="28" text-anchor="middle">🤵</text>
            <text x="90" y="90" fill="#f8fafc" font-family="sans-serif" font-size="11" text-anchor="middle" font-weight="bold">Person A</text>
            <text x="90" y="110" fill="#00f3ff" font-family="sans-serif" font-size="9" text-anchor="middle">🔓 Open Access</text>

            <!-- Profile Card 2 Locked -->
            <rect x="150" y="30" width="100" height="100" rx="14" fill="#121824" stroke="#bd00ff" stroke-width="2"/>
            <text x="200" y="65" font-size="28" text-anchor="middle">👩‍💼</text>
            <text x="200" y="90" fill="#f8fafc" font-family="sans-serif" font-size="11" text-anchor="middle" font-weight="bold">Executive</text>
            <text x="200" y="110" fill="#bd00ff" font-family="sans-serif" font-size="9" text-anchor="middle">🔒 PIN Locked</text>

            <!-- Add Profile Card -->
            <rect x="260" y="30" width="100" height="100" rx="14" fill="#121824" stroke="#00ff9d" stroke-dasharray="4" stroke-width="2"/>
            <text x="310" y="70" font-size="28" fill="#00ff9d" text-anchor="middle">➕</text>
            <text x="310" y="98" fill="#00ff9d" font-family="sans-serif" font-size="11" text-anchor="middle" font-weight="bold">Add Profile</text>
          </svg>
          <div style="color: #c084fc; font-size: 13px; font-weight: 600; margin-top: 8px;">Step 2 Demo: Netflix Profile Grid & PIN Locks</div>
        </div>
        """, unsafe_allow_html=True)

    # ── TAB 3: Create New Profile ──────────────────────────────────────────────
    with g_tab3:
        st.markdown("#### 3. Creating & Customizing Financial Parameters")
        st.markdown("""
        1. Click **➕ Create Profile** on the chooser grid or sidebar.
        2. Set **Monthly Income**, **Expenses**, **Savings Balance**, **Investments**, and **Debt Balances**.
        3. Enter **Debt APR (%)** and **Expected Investment Returns (% p.a.)**.
        4. Define your **Primary Financial Goal** (e.g. `house_downpayment`, Target Amount `$30,000`, Deadline Date).
        5. Optionally set a **4-Digit Profile PIN** for privacy and click **🚀 Save & Activate Profile**.
        """)

        st.markdown("""
        <div style="background: #0d1017; border: 1.5px solid rgba(0, 255, 157, 0.4); border-radius: 16px; padding: 20px; text-align: center; margin: 15px 0;">
          <svg width="100%" height="160" viewBox="0 0 400 160" style="max-width: 400px;">
            <rect x="50" y="20" width="300" height="120" rx="14" fill="#121824" stroke="#00ff9d" stroke-width="1.5"/>
            <text x="200" y="45" fill="#00ff9d" font-family="sans-serif" font-size="13" text-anchor="middle" font-weight="bold">➕ Create New Financial Profile</text>
            <text x="80" y="70" fill="#cbd5e1" font-family="sans-serif" font-size="10">Income: $6,000</text>
            <text x="220" y="70" fill="#cbd5e1" font-family="sans-serif" font-size="10">Expenses: $2,800</text>
            <text x="80" y="95" fill="#cbd5e1" font-family="sans-serif" font-size="10">Goal: house_downpayment</text>
            <text x="220" y="95" fill="#cbd5e1" font-family="sans-serif" font-size="10">Target: $30,000</text>
            <rect x="120" y="110" width="160" height="20" rx="8" fill="#00ff9d"/>
            <text x="200" y="124" fill="#08090d" font-family="sans-serif" font-size="10" text-anchor="middle" font-weight="bold">🚀 Save & Activate Profile</text>
          </svg>
          <div style="color: #00ff9d; font-size: 13px; font-weight: 600; margin-top: 8px;">Step 3 Demo: Parameter & Goal Configuration</div>
        </div>
        """, unsafe_allow_html=True)

    # ── TAB 4: LP Solver & PDF Report ──────────────────────────────────────────
    with g_tab4:
        st.markdown("#### 4. Running Optimization & Downloading Reports")
        st.markdown("""
        - **5-Branch Allocation**: The PuLP engine computes exact monthly surplus distribution across Emergency, Debt Avalanche, Growth Assets, Savings, and Goals.
        - **Market Radar**: View live bluechip stock trajectories (`NVDA`, `AAPL`, `RELIANCE`) and guaranteed yield benchmarks (`PPF 7.1%`, `Bank FDs`).
        - **Financial Stress Tests**: Use the sidebar to trigger Income Cuts, Rate Surges, and Expense Shocks to test scenario resilience.
        - **📄 PDF Advisory Report**: Click **Download Executive Financial Advisory Report (PDF)** to save an executive summary document.
        """)

        st.markdown("""
        <div style="background: #0d1017; border: 1.5px solid rgba(0, 243, 255, 0.4); border-radius: 16px; padding: 20px; text-align: center; margin: 15px 0;">
          <svg width="100%" height="160" viewBox="0 0 400 160" style="max-width: 400px;">
            <circle cx="120" cy="80" r="45" fill="none" stroke="#00f3ff" stroke-width="12" stroke-dasharray="210 70"/>
            <text x="120" y="85" fill="#f8fafc" font-family="sans-serif" font-size="12" text-anchor="middle" font-weight="bold">95% Goal</text>
            <rect x="210" y="45" width="150" height="70" rx="10" fill="#121824" stroke="#00f3ff" stroke-width="1"/>
            <text x="285" y="70" fill="#00f3ff" font-family="sans-serif" font-size="11" text-anchor="middle" font-weight="bold">Health Score: 85/100</text>
            <rect x="220" y="85" width="130" height="20" rx="6" fill="#00f3ff"/>
            <text x="285" y="99" fill="#08090d" font-family="sans-serif" font-size="9" text-anchor="middle" font-weight="bold">📄 Download PDF Report</text>
          </svg>
          <div style="color: #00f3ff; font-size: 13px; font-weight: 600; margin-top: 8px;">Step 4 Demo: LP Optimization & Executive PDF Export</div>
        </div>
        """, unsafe_allow_html=True)


def render_help_button(location_key: str = "login"):
    """Renders a pulsing, eye-catching floating question mark button that attracts user attention
    and opens the Interactive User Guide Dialog Modal when clicked.
    """
    st.markdown("""
    <style>
    @keyframes neonPulse {
      0% { box-shadow: 0 0 10px #00f3ff, 0 0 20px rgba(0, 243, 255, 0.5); transform: scale(1); }
      50% { box-shadow: 0 0 25px #00f3ff, 0 0 45px #bd00ff; transform: scale(1.06); }
      100% { box-shadow: 0 0 10px #00f3ff, 0 0 20px rgba(0, 243, 255, 0.5); transform: scale(1); }
    }
    
    .help-fab-container {
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 15px auto 25px;
    }
    
    .help-fab-badge {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      background: linear-gradient(135deg, #121824 0%, #0d1017 100%);
      border: 2px solid #00f3ff;
      border-radius: 30px;
      padding: 10px 20px;
      color: #00f3ff !original_color;
      font-family: 'Outfit', sans-serif;
      font-size: 15px;
      font-weight: 800;
      letter-spacing: 0.5px;
      animation: neonPulse 2.5s infinite ease-in-out;
      cursor: pointer;
    }
    </style>
    """, unsafe_allow_html=True)

    col_h1, col_h2, col_h3 = st.columns([1, 2, 1])
    with col_h2:
        if st.button("❓ How it Works & Platform Guide (Click to Popup)", key=f"help_guide_btn_{location_key}", type="primary", use_container_width=True):
            show_user_guide_dialog()

"""
utils/ui_theme.py

Global design tokens, Google-style design system,
and WCAG 2.1 AA Accessibility & Usability CSS rules.
"""

import streamlit as st


def apply_theme():
    """Inject global CSS, design tokens, WCAG 2.1 AA accessibility rules,
    keyboard focus rings, and high-visibility dark mode contrast.
    """
    fonts_and_css = """<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
  /* High-Contrast WCAG 2.1 AA Compliant Color Tokens */
  --bg: #08090d;
  --surface: #0d1017;
  --muted: #cbd5e1;
  --fg: #ffffff;
  --accent: #00f3ff;
  --accent-strong: #00f3ff;
  --purple: #c084fc;
  --border: rgba(0, 243, 255, 0.35);

  /* Typography scale */
  --font-display: 'Outfit', 'Plus Jakarta Sans', 'Manrope', sans-serif;
  --font-ui: 'Manrope', system-ui, -apple-system, sans-serif;

  --type-display: 56px;
  --type-h1: 36px;
  --type-h2: 26px;
  --type-h3: 18px;
  --type-body: 16px;
  --type-small: 13px;

  --measure: 70ch;
  --page-gutter: 48px;
}

/* Base page resets */
html, body, #root, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important;
  color: var(--fg) !important;
}

body, [class*="css"] {
  font-family: var(--font-ui) !important;
}

/* ACCESSIBILITY: KEYBOARD FOCUS VISIBILITY (WCAG 2.4.7) */
*:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, [tabindex="0"]:focus-visible {
  outline: 3px solid #00f3ff !important;
  outline-offset: 3px !important;
  box-shadow: 0 0 15px rgba(0, 243, 255, 0.6) !important;
}

/* HIGH-CONTRAST TEXT & READABILITY (WCAG 1.4.3) */
p, span, div, caption, label, h1, h2, h3, h4, h5, h6 {
  color: #ffffff !important;
  line-height: 1.6 !important;
}

.stMarkdown, .stMarkdown p {
  color: #f1f5f9 !important;
  font-size: 15px !important;
}

/* Streamlit Form Input Labels & Accessible Fields */
.stTextInput label, .stNumberInput label, .stSelectbox label, .stSlider label, .stDateInput label, .stRadio label {
  color: #ffffff !important;
  font-size: 15px !important;
  font-weight: 700 !important;
  letter-spacing: 0.3px !important;
  margin-bottom: 6px !important;
}

/* HUMAN-CRAFTED MICRO-ANIMATIONS & SMOOTH TRANSITIONS */
@keyframes smoothFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes gentlePulse {
  0% { box-shadow: 0 0 15px rgba(0, 243, 255, 0.15); }
  50% { box-shadow: 0 0 25px rgba(0, 243, 255, 0.35); }
  100% { box-shadow: 0 0 15px rgba(0, 243, 255, 0.15); }
}

/* Page & Container Fade-In */
.main .block-container {
  animation: smoothFadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

/* Button Smooth Physics & Hover Lift */
button, .stButton > button, div[data-testid="stFormSubmitButton"] > button {
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
  border-radius: 12px !important;
  font-weight: 700 !important;
  letter-spacing: 0.3px !important;
}

button:hover, .stButton > button:hover {
  transform: translateY(-3px) scale(1.01) !important;
  box-shadow: 0 8px 25px rgba(0, 243, 255, 0.3) !important;
}

button:active, .stButton > button:active {
  transform: translateY(1px) scale(0.98) !important;
}

/* Form Inputs styling & Hover Glow */
input, select, textarea, div[data-baseweb="input"], div[data-baseweb="select"] {
  background-color: #121824 !important;
  color: #ffffff !important;
  border: 1.5px solid rgba(0, 243, 255, 0.35) !important;
  border-radius: 12px !important;
  padding: 10px 14px !important;
  font-size: 15px !important;
  transition: all 0.25s ease !important;
}

input:hover, select:hover, div[data-baseweb="input"]:hover {
  border-color: #00f3ff !important;
  box-shadow: 0 0 12px rgba(0, 243, 255, 0.2) !important;
}

input::placeholder {
  color: #94a3b8 !important;
}

/* Accessible Tab Headers & Smooth Transitions */
[data-baseweb="tab"] {
  color: #cbd5e1 !important;
  font-size: 16px !important;
  font-weight: 700 !important;
  padding: 14px 22px !important;
  border-radius: 10px 10px 0 0 !important;
  transition: all 0.25s ease !important;
}

[data-baseweb="tab"]:hover {
  color: #00f3ff !important;
  background: rgba(0, 243, 255, 0.04) !important;
}

[aria-selected="true"] {
  color: #00f3ff !important;
  border-bottom: 3.5px solid #00f3ff !important;
  background: rgba(0, 243, 255, 0.08) !important;
}

/* Accessible Tooltip & Help Badge */
.help-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(0, 243, 255, 0.12);
  border: 1px solid rgba(0, 243, 255, 0.4);
  color: #00f3ff !important;
  padding: 5px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  transition: all 0.25s ease;
}

.help-badge:hover {
  transform: translateY(-2px);
  background: rgba(0, 243, 255, 0.2);
}

/* Google-Style Auth Card Container */
.google-auth-card {
  max-width: 500px;
  margin: 40px auto;
  background: #0d1017;
  border: 1.5px solid rgba(0, 243, 255, 0.35);
  border-radius: 28px;
  padding: 40px 36px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.8), 0 0 30px rgba(0, 243, 255, 0.15);
  text-align: center;
  animation: smoothFadeIn 0.5s ease-out forwards;
}

/* Reduced motion preference (WCAG 2.3.3) */
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.001ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
    scroll-behavior: auto !important;
  }
}

/* Utility spacing */
.u-container { max-width: 1200px; margin: 0 auto; padding: 0 var(--page-gutter); }
.u-vert-xl { padding-top: 64px; padding-bottom: 64px; }
.u-vert-lg { padding-top: 48px; padding-bottom: 48px; }
.u-vert-md { padding-top: 32px; padding-bottom: 32px; }

/* Headline styles */
.display-heading {
  font-family: var(--font-display) !important;
  font-size: var(--type-display) !important;
  font-weight: 800 !important;
  line-height: 1.08 !important;
  margin: 0 0 16px !important;
  letter-spacing: -0.8px !important;
  color: #ffffff !important;
}
.h1 { font-size: var(--type-h1) !important; margin: 0 0 12px !important; font-weight: 700 !important; color: #ffffff !important; }
.h2 { font-size: var(--type-h2) !important; margin: 0 0 10px !important; font-weight: 600 !important; color: #ffffff !important; }
.p { font-size: var(--type-body) !important; color: #cbd5e1 !important; max-width: var(--measure) !important; }
.eyebrow { font-size: var(--type-small) !important; text-transform: uppercase !important; color: #00f3ff !important; letter-spacing: 1.5px !important; font-weight: 700 !important; margin-bottom: 10px !important; }

/* Sidebar styling */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(13,16,23,0.98), rgba(8,9,13,0.98)) !important;
  border-right: 1.5px solid var(--border) !important;
}

/* Accessible Metric Cards with Hover Lift & Soft Glow */
[data-testid="stMetric"] {
  background: rgba(15, 23, 42, 0.95) !important;
  border: 1.5px solid var(--border) !important;
  border-radius: 18px !important;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4) !important;
  padding: 20px !important;
  transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

[data-testid="stMetric"]:hover {
  transform: translateY(-4px) !important;
  box-shadow: 0 14px 35px rgba(0, 243, 255, 0.25) !important;
  border-color: #00f3ff !important;
}

[data-testid="stMetricValue"] {
  color: var(--accent) !important;
  font-family: var(--font-display) !important;
  font-size: 32px !important;
  font-weight: 800 !important;
}
</style>"""
    st.markdown(fonts_and_css, unsafe_allow_html=True)

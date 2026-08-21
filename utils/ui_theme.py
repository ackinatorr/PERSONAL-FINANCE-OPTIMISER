"""
utils/ui_theme.py

Global design tokens, Google-inspired authentication UI styling,
and high-contrast dark mode CSS rules.
"""

import streamlit as st


def apply_theme():
    """Inject global CSS, Google-style design tokens, typography scale,
    and high-visibility dark mode contrast rules.
    """
    fonts_and_css = """<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;700&family=Manrope:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,400;0,700;1,600&display=swap');

:root {
  /* Color tokens */
  --bg: #08090d;
  --surface: #0d1017;
  --muted: #cbd5e1;
  --fg: #f8fafc;
  --accent: #00f3ff;
  --accent-strong: #00f3ff;
  --purple: #bd00ff;
  --border: rgba(0, 243, 255, 0.25);

  /* Typography scale */
  --font-display: 'DM Mono', 'Playfair Display', monospace, serif;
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

/* HIGH-VISIBILITY DARK MODE TEXT & LABELS */
p, span, div, caption, label, h1, h2, h3, h4, h5, h6 {
  color: #f8fafc !important;
}

.stMarkdown, .stMarkdown p {
  color: #e2e8f0 !important;
}

/* Streamlit Form Input Labels & Elements */
.stTextInput label, .stNumberInput label, .stSelectbox label, .stSlider label, .stDateInput label, .stRadio label {
  color: #f8fafc !important;
  font-size: 14px !important;
  font-weight: 700 !important;
  letter-spacing: 0.3px !important;
}

/* Form Inputs styling */
input, select, textarea, div[data-baseweb="input"], div[data-baseweb="select"] {
  background-color: #121824 !important;
  color: #f8fafc !important;
  border-color: rgba(0, 243, 255, 0.35) !important;
  border-radius: 8px !important;
}

input::placeholder {
  color: #94a3b8 !important;
}

/* Tab Headers Contrast */
[data-baseweb="tab"] {
  color: #cbd5e1 !important;
  font-size: 15px !important;
  font-weight: 700 !important;
  padding: 12px 18px !important;
}

[aria-selected="true"] {
  color: #00f3ff !important;
  border-bottom: 3px solid #00f3ff !important;
}

/* Google-Style Auth Card Container */
.google-auth-card {
  max-width: 480px;
  margin: 40px auto;
  background: #0d1017;
  border: 1px solid rgba(0, 243, 255, 0.3);
  border-radius: 28px;
  padding: 40px 36px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.75), 0 0 30px rgba(0, 243, 255, 0.15);
  text-align: center;
}

.google-logo-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 56px;
  height: 56px;
  background: #121824;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.15);
  margin-bottom: 20px;
}

/* Reduced motion preference */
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
  line-height: 0.98 !important;
  margin: 0 0 16px !important;
  letter-spacing: -0.5px !important;
  color: #f8fafc !important;
}
.h1 { font-size: var(--type-h1) !important; margin: 0 0 12px !important; font-weight: 700 !important; color: #f8fafc !important; }
.h2 { font-size: var(--type-h2) !important; margin: 0 0 10px !important; font-weight: 600 !important; color: #f8fafc !important; }
.p { font-size: var(--type-body) !important; color: #cbd5e1 !important; max-width: var(--measure) !important; }
.eyebrow { font-size: var(--type-small) !important; text-transform: uppercase !important; color: #00f3ff !important; letter-spacing: 1.5px !important; font-weight: 700 !important; margin-bottom: 10px !important; }

/* Sidebar styling */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(13,16,23,0.98), rgba(8,9,13,0.98)) !important;
  border-right: 1px solid var(--border) !important;
}

/* Metric Cards & Dialog Overrides */
[data-testid="stMetric"] {
  background: rgba(15, 23, 42, 0.95) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
  box-shadow: 0 0 20px rgba(0, 243, 255, 0.12) !important;
  padding: 16px !important;
}
[data-testid="stMetricValue"] {
  color: var(--accent) !important;
  font-family: var(--font-display) !important;
  font-size: 28px !important;
}
</style>"""
    st.markdown(fonts_and_css, unsafe_allow_html=True)

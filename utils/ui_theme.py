"""
utils/ui_theme.py

Global design tokens and theme application for the editorial redesign.
Call apply_theme() early in the Streamlit app to inject CSS variables, fonts,
accessibility helpers, and utility classes used across components.
"""

import streamlit as st


def apply_theme():
    """Inject global CSS, design tokens, typography scale, reduced-motion handling,
    focus styles, and utility classes into the Streamlit app page.
    """
    css = """
<!-- Fonts -->
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;700&family=Manrope:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,400;0,700;1,600&display=swap" rel="stylesheet">
<style>
:root {
  /* Color tokens */
  --bg: #08090d;
  --surface: #0d1017;
  --muted: #94a3b8;
  --fg: #f8fafc;
  --accent: #00f3ff;
  --accent-strong: #00f3ff;
  --purple: #bd00ff;
  --border: rgba(0, 243, 255, 0.2);

  /* Typography scale */
  --font-display: 'DM Mono', 'Playfair Display', monospace, serif;
  --font-ui: 'Manrope', system-ui, -apple-system, sans-serif;

  --type-display: 64px; /* large editorial display */
  --type-h1: 40px;
  --type-h2: 28px;
  --type-h3: 18px;
  --type-body: 16px;
  --type-small: 13px;

  --measure: 70ch; /* comfortable measure for copy */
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
.u-vert-xl { padding-top: 96px; padding-bottom: 96px; }
.u-vert-lg { padding-top: 64px; padding-bottom: 64px; }
.u-vert-md { padding-top: 40px; padding-bottom: 40px; }

/* Headline styles */
.display-heading {
  font-family: var(--font-display) !important;
  font-size: var(--type-display) !important;
  line-height: 0.95 !important;
  margin: 0 0 18px !important;
  letter-spacing: -1px !important;
  color: var(--fg) !important;
}
.h1 { font-size: var(--type-h1) !important; margin: 0 0 12px !important; font-weight: 700 !important; color: var(--fg) !important; }
.h2 { font-size: var(--type-h2) !important; margin: 0 0 10px !important; font-weight: 600 !important; color: var(--fg) !important; }
.p { font-size: var(--type-body) !important; color: var(--muted) !important; max-width: var(--measure) !important; }
.eyebrow { font-size: var(--type-small) !important; text-transform: uppercase !important; color: var(--muted) !important; letter-spacing: 1.2px !important; margin-bottom: 12px !important; }

/* Minimal navigation */
.header { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:20px 0; }
.brand { font-family: var(--font-display); font-size:22px; color:var(--fg); letter-spacing: -0.5px; }
.nav { display:flex; gap:22px; align-items:center; }
.nav a { color: var(--muted); text-decoration:none; font-size:14px; }
.nav a:hover, .nav a:focus { color: var(--fg); outline: none; }
.cta { background: var(--accent-strong); color: #08090d; padding: 8px 14px; border-radius:6px; text-decoration:none; font-weight:600; }

/* Hero layout */
.hero { display:grid; grid-template-columns: 1fr 420px; gap:64px; align-items:center; padding-top:16px; }
@media (max-width: 900px) {
  .hero { grid-template-columns: 1fr; gap:28px; }
  .display-heading { font-size: 40px !important; }
}

/* Editorial image block */
.image-block { border-radius:12px; overflow:hidden; display:block; box-shadow: 0 18px 60px rgba(2,6,23,0.6); }
.image-block img { display:block; width:100%; height:auto; }

/* Subtle divider between sections */
.section-sep { height:1px; background: var(--border); margin: 56px 0; }

/* Focus states for accessibility */
:focus { outline: 2px dashed var(--accent); outline-offset: 4px; }

/* Utility for reveal animations (used by ScrollTrigger) */
.reveal { opacity:0; transform: translateY(24px); will-change: transform, opacity; }

/* Prevent Streamlit default over-styling for some elements */
[data-testid="stSidebar"] { background: linear-gradient(180deg, rgba(255,255,255,0.02), transparent) !important; border-right: 1px solid var(--border) !important; }

/* Metric Cards & Dialog Overrides */
[data-testid="stMetric"] {
  background: rgba(15, 23, 42, 0.85) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
  box-shadow: 0 0 20px rgba(0, 243, 255, 0.12) !important;
}
[data-testid="stMetricValue"] {
  color: var(--accent) !important;
  font-family: var(--font-display) !important;
}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)

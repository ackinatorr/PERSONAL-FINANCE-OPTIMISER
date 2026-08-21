"""
utils/ui_components.py

Small set of presentation helpers used by the editorial redesign.
Contains: render_header, render_hero.
These rely on the CSS tokens injected by utils/ui_theme.apply_theme().
"""

from typing import Optional
import streamlit as st
from streamlit.components.v1 import html


def render_header(brand: str = "Personal Finance Optimiser", nav_links: Optional[list] = None, cta_text: Optional[str] = None):
    """Render a minimal top header using the theme tokens.
    nav_links: list of (label, href) tuples. cta_text is rendered as a right-aligned action.
    """
    nav_links = nav_links or [("Home", "#"), ("About", "#"), ("Docs", "#")]

    links_html = """
    <nav class="nav">
    """
    for label, href in nav_links:
        links_html += f'<a href="{href}">{label}</a>'
    links_html += "</nav>"

    cta_html = f'<a class="cta" href="#">{cta_text}</a>' if cta_text else ""

    header_html = f"""
<div class="u-container header">
  <div class="brand">{brand}</div>
  <div style="display:flex; align-items:center; gap:18px;">
    {links_html}
    {cta_html}
  </div>
</div>
"""
    st.markdown(header_html, unsafe_allow_html=True)


def render_hero(eyebrow: str, headline: str, subhead: str, cta_text: str = "Get my plan", image_url: Optional[str] = None, hero_id: str = "main-hero"):
    """Render an editorial hero composed using the global tokens.

    The function renders accessible markup and returns True if the CTA button was pressed.
    """
    # Build image block if provided
    image_block = ""
    if image_url:
        image_block = f"""
<div class="image-block" aria-hidden="true">
  <img src="{image_url}" alt="" />
</div>
"""

    hero_html = f"""
<section id="{hero_id}" class="u-container hero u-vert-xl" tabindex="-1">
  <div>
    <div class="eyebrow">{eyebrow}</div>
    <h1 class="display-heading">{headline}</h1>
    <p class="p">{subhead}</p>
    <div style="height:28px"></div>
    <div>
      <button id="hero-cta" style="background:var(--accent-strong); color:white; padding:12px 18px; border-radius:8px; border:none; font-weight:700; cursor:pointer;">{cta_text}</button>
    </div>
  </div>
  <div>
    {image_block}
  </div>
</section>

<script>
// Wire the native button to dispatch a custom event so Streamlit can detect if needed.
(function(){{
  try {{
    const btn = document.getElementById('hero-cta');
    if(btn) {{
      btn.addEventListener('click', function(e){{
        // Visual micro interaction
        btn.style.transform = 'translateY(-2px)';
        setTimeout(()=> btn.style.transform = '', 120);
        // Post a message to parent (useful if embedded)
        try {{ window.parent.postMessage({{type:'hero-cta-clicked'}}, '*'); }} catch(e){{}}
      }});
    }}
  }} catch(e){{}}
}})();
</script>
"""

    # Use Streamlit components.html to ensure the script runs reliably
    html(hero_html, height=420)

    # Also provide a fallback Streamlit button for accessibility / server-side handling
    return st.button(cta_text, key="hero_cta_button")

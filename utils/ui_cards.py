"""
utils/ui_cards.py

Provides a Streamlit helper to render glassmorphism + 3D hover cards using VanillaTilt.
Call render_glass_cards(...) from your Streamlit app to embed the interactive cards.

This version improves dark-mode contrast by using CSS variables and a prefers-color-scheme: dark block.
"""

from streamlit.components.v1 import html
import html as html_lib


def render_glass_cards(snapshot_text: str = None, projection_text: str = None, height: int = 320):
    """Render two glassmorphism cards with 3D hover/tilt using VanillaTilt.

    snapshot_text and projection_text are optional — if not provided, placeholder text is shown.
    height controls the component iframe height.
    """

    snapshot_text = html_lib.escape(snapshot_text or "Monthly surplus: $2,400 • Savings rate: 28%")
    projection_text = html_lib.escape(projection_text or "Net worth in 12M: $85,000")

    html_content = f"""
<style>
:root{{
  /* Base tokens (light mode) */
  --card-w: 340px;
  --card-h: 220px;
  --glass-bg-light: linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.03));
  --glass-border-light: rgba(255,255,255,0.12);
  --glass-text-light: #e6eefc;
  --glass-shadow-light: 0 8px 30px rgba(2,6,23,0.35);

  /* Accent */
  --accent: #3b82f6; /* bright blue */
}

/* Dark-mode overrides */
@media (prefers-color-scheme: dark) {{
  :root{{
    --glass-bg-dark: linear-gradient(180deg, rgba(18,24,33,0.52), rgba(12,15,20,0.32));
    --glass-border-dark: rgba(255,255,255,0.06);
    --glass-text-dark: #f8fafc; /* near-white for high contrast */
    --glass-shadow-dark: 0 10px 40px rgba(0,0,0,0.6);
    --accent: #60a5fa; /* slightly lighter blue for dark bg */
  }}
}}

body {{ margin:0; font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; }}

/* glass card */
.glass-card{{
  width: var(--card-w);
  height: var(--card-h);
  padding: 20px;
  border-radius: 16px;
  /* choose background based on color scheme */
  background: var(--glass-bg-light);
  border: 1px solid var(--glass-border-light);
  box-shadow: var(--glass-shadow-light);
  backdrop-filter: blur(10px) saturate(140%);
  -webkit-backdrop-filter: blur(10px) saturate(140%);
  color: var(--glass-text-light);
  transform-style: preserve-3d;
  transition: transform 300ms ease, box-shadow 300ms ease, background 200ms ease, border-color 200ms ease;
  display:flex;
  flex-direction:column;
  justify-content:center;
  align-items:flex-start;
  position:relative;
}

/* apply dark tokens when in dark mode */
@media (prefers-color-scheme: dark) {{
  .glass-card{{
    background: var(--glass-bg-dark);
    border: 1px solid var(--glass-border-dark);
    box-shadow: var(--glass-shadow-dark);
    color: var(--glass-text-dark);
  }}
}}

/* content inside card */
.glass-card h3{{ margin:0 0 8px; font-size:1.15rem; color: inherit; text-shadow: 0 1px 0 rgba(0,0,0,0.15); }}
.glass-card p{{ margin:0; opacity:0.95; font-size:0.95rem; color: inherit; }}

/* subtle highlight */
.glass-card::after{{
  content: "";
  position:absolute;
  inset:0;
  border-radius:16px;
  pointer-events:none;
  background: linear-gradient(120deg, rgba(255,255,255,0.04), transparent 30%);
  mix-blend-mode: overlay;
}}

/* make the highlight subtler in dark mode */
@media (prefers-color-scheme: dark) {{
  .glass-card::after{{
    background: linear-gradient(120deg, rgba(255,255,255,0.02), transparent 40%);
    mix-blend-mode: normal;
  }}
}}

/* glare element for extra depth (works with VanillaTilt glare) */
.vt-glare {{
  border-radius: 16px;
}}

/* mobile / low-power devices: reduce blur and shadows */
@media (max-width: 640px), (prefers-reduced-motion: reduce) {{
  .glass-card{{
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
    box-shadow: 0 6px 18px rgba(0,0,0,0.28);
    transition: transform 180ms ease, box-shadow 180ms ease;
  }}
  .glass-card::after{{ display:none; }}
}}

/* reveal helper for scroll-triggered animation */
.reveal {{
  opacity: 0;
  transform: translateY(24px);
  will-change: transform, opacity;
}}

</style>

<div style="display:flex; gap:24px; align-items:center; padding:12px;">
  <div class="glass-card reveal" data-tilt data-tilt-max="18" data-tilt-speed="400" data-tilt-glare="true" data-tilt-max-glare="0.25">
    <h3>💠 Optimiser Snapshot</h3>
    <p id="snap">{snapshot_text}</p>
  </div>
  <div class="glass-card reveal" data-tilt data-tilt-max="14" data-tilt-speed="350" data-tilt-glare="true" data-tilt-max-glare="0.15">
    <h3>📈 Projection</h3>
    <p id="proj">{projection_text}</p>
  </div>
</div>

<!-- VanillaTilt via CDN -->
<script src="https://cdn.jsdelivr.net/npm/vanilla-tilt@1.7.2/dist/vanilla-tilt.min.js"></script>
<script>
  // Initialize VanillaTilt for elements with data-tilt attributes
  (function(){
    const els = document.querySelectorAll("[data-tilt]");
    if(!els || els.length === 0) return;
    VanillaTilt.init(els, {
      max: 18,
      speed: 400,
      glare: true,
      "max-glare": 0.25,
      scale: 1.03,
      perspective: 1000
    });

    // Respect prefers-reduced-motion: destroy tilt if user prefers reduced motion
    try {{
      if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {{
        document.querySelectorAll('[data-tilt]').forEach(el => el.vanillaTilt && el.vanillaTilt.destroy());
      }}
    }} catch(e){{ /* ignore */ }}

    // Disable glare & heavy tilt on small screens
    try {{
      const small = window.matchMedia('(max-width: 640px)').matches;
      if (small) {{
        document.querySelectorAll('[data-tilt]').forEach(el => {{
          el.setAttribute('data-tilt-glare', 'false');
          if (el.vanillaTilt) {{
            el.vanillaTilt.settings.max = 8;
            el.vanillaTilt.settings.scale = 1.01;
          }}
        }});
      }}
    }} catch(e){{}}
  })();
</script>
"""

    # Render into Streamlit
    html(html_content, height=height)

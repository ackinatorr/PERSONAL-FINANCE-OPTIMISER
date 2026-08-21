"""
utils/ui_cards.py

Provides a Streamlit helper to render glassmorphism + 3D hover cards using VanillaTilt.
Call render_glass_cards(...) from your Streamlit app to embed the interactive cards.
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
  --glass-bg: rgba(255,255,255,0.06);
  --glass-border: rgba(255,255,255,0.12);
  --accent: rgba(59,130,246,0.9);
  --card-w: 340px;
  --card-h: 220px;
}}
body {{ margin:0; font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; }}

/* glass card */
.glass-card{{
  width: var(--card-w);
  height: var(--card-h);
  padding: 20px;
  border-radius: 16px;
  background: linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.03));
  border: 1px solid var(--glass-border);
  box-shadow: 0 8px 30px rgba(2,6,23,0.35);
  backdrop-filter: blur(10px) saturate(140%);
  -webkit-backdrop-filter: blur(10px) saturate(140%);
  color: #e6eefc;
  transform-style: preserve-3d;
  transition: transform 300ms ease, box-shadow 300ms ease;
  display:flex;
  flex-direction:column;
  justify-content:center;
  align-items:flex-start;
  position:relative;
}

/* content inside card */
.glass-card h3{{ margin:0 0 8px; font-size:1.15rem; color: #fff; }}
.glass-card p{{ margin:0; opacity:0.95; font-size:0.95rem; color: #e6eefc }}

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

/* glare element for extra depth (works with VanillaTilt glare) */
.vt-glare {{
  border-radius: 16px;
}}

@media (prefers-reduced-motion: reduce) {{
  .glass-card {{ transition: none; transform: none !important; }}
}}
</style>

<div style="display:flex; gap:24px; align-items:center; padding:12px;">
  <div class="glass-card" data-tilt data-tilt-max="18" data-tilt-speed="400" data-tilt-glare="true" data-tilt-max-glare="0.25">
    <h3>💠 Optimiser Snapshot</h3>
    <p id="snap">{snapshot_text}</p>
  </div>
  <div class="glass-card" data-tilt data-tilt-max="14" data-tilt-speed="350" data-tilt-glare="true" data-tilt-max-glare="0.15">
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
  })();
</script>
"""

    # Render into Streamlit
    html(html_content, height=height)

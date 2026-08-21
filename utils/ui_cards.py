"""
utils/ui_cards.py

Provides a Streamlit helper to render glassmorphism + 3D hover cards using VanillaTilt.
Call render_glass_cards(...) from your Streamlit app to embed the interactive cards.
"""

from streamlit.components.v1 import html
import html as html_lib


def render_glass_cards(snapshot_text: str = None, projection_text: str = None, height: int = 320):
    """Render two glassmorphism cards with 3D hover/tilt using VanillaTilt."""

    snapshot_text = html_lib.escape(snapshot_text or "Monthly surplus: $2,400 • Savings rate: 28%")
    projection_text = html_lib.escape(projection_text or "Net worth in 12M: $85,000")

    html_template = """
<style>
:root{
  --card-w: 340px;
  --card-h: 220px;
  --glass-bg-light: linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.03));
  --glass-border-light: rgba(255,255,255,0.12);
  --glass-text-light: #e6eefc;
  --glass-shadow-light: 0 8px 30px rgba(2,6,23,0.35);
  --accent: #00f3ff;
}

@media (prefers-color-scheme: dark) {
  :root{
    --glass-bg-dark: linear-gradient(180deg, rgba(18,24,33,0.85), rgba(12,15,20,0.65));
    --glass-border-dark: rgba(0,243,255,0.25);
    --glass-text-dark: #f8fafc;
    --glass-shadow-dark: 0 10px 40px rgba(0,0,0,0.6);
    --accent: #00f3ff;
  }
}

body { margin:0; font-family: Inter, system-ui, -apple-system, sans-serif; background: transparent; }

.glass-card {
  width: var(--card-w);
  height: var(--card-h);
  padding: 20px;
  border-radius: 16px;
  background: var(--glass-bg-dark);
  border: 1px solid var(--glass-border-dark);
  box-shadow: var(--glass-shadow-dark);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: var(--glass-text-dark);
  transform-style: preserve-3d;
  transition: transform 300ms ease, box-shadow 300ms ease;
  display:flex;
  flex-direction:column;
  justify-content:center;
  align-items:flex-start;
  position:relative;
}

.glass-card h3 { margin:0 0 8px; font-size:1.15rem; color: #00f3ff; }
.glass-card p { margin:0; opacity:0.95; font-size:0.95rem; color: inherit; }

.reveal {
  opacity: 1;
  transform: translateY(0);
}
</style>

<div style="display:flex; gap:24px; align-items:center; padding:12px;">
  <div class="glass-card reveal" data-tilt data-tilt-max="18" data-tilt-speed="400">
    <h3>💠 Optimiser Snapshot</h3>
    <p id="snap">__SNAP__</p>
  </div>
  <div class="glass-card reveal" data-tilt data-tilt-max="14" data-tilt-speed="350">
    <h3>📈 Projection</h3>
    <p id="proj">__PROJ__</p>
  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/vanilla-tilt@1.7.2/dist/vanilla-tilt.min.js"></script>
<script>
  (function(){
    const els = document.querySelectorAll("[data-tilt]");
    if(els && els.length > 0) {
      VanillaTilt.init(els, { max: 15, speed: 400, glare: true, "max-glare": 0.2 });
    }
  })();
</script>
"""
    html_content = html_template.replace("__SNAP__", snapshot_text).replace("__PROJ__", projection_text)
    html(html_content, height=height)

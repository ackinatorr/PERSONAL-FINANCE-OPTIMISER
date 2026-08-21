"""
utils/scroll_effects.py

Injects a small JS + CSS bundle into Streamlit that integrates Lenis (smooth/inertia scrolling)
with GSAP + ScrollTrigger for scroll-based animations.
"""

from streamlit.components.v1 import html


def inject_scroll_effects(height: int = 0, disable_on_mobile: bool = True):
    """Inject scroll effects (Lenis + GSAP ScrollTrigger) into the page."""

    html_content = """
<style>
.reveal {
  opacity: 0;
  transform: translateY(40px);
  will-change: transform, opacity;
}
</style>

<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/ScrollTrigger.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@studio-freight/lenis@1.0.32/bundled/lenis.min.js"></script>

<script>
(function(){
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  if (typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined' || typeof Lenis === 'undefined') return;

  gsap.registerPlugin(ScrollTrigger);

  const lenis = new Lenis({
    duration: 1.2,
    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
    smooth: true,
    direction: 'vertical',
  });

  function raf(time) {
    lenis.raf(time);
    ScrollTrigger.update();
    requestAnimationFrame(raf);
  }
  requestAnimationFrame(raf);

  function initRevealAnimations() {
    gsap.utils.toArray('.reveal').forEach(el => {
      gsap.fromTo(el, { y: 40, opacity: 0 }, {
        y: 0, opacity: 1, duration: 0.9, ease: 'power3.out',
        scrollTrigger: { trigger: el, start: 'top 80%', once: true }
      });
    });
  }

  initRevealAnimations();
})();
</script>
"""
    html(html_content, height=height)

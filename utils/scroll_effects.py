"""
utils/scroll_effects.py

Injects a small JS + CSS bundle into Streamlit that integrates Lenis (smooth/inertia scrolling)
with GSAP + ScrollTrigger for scroll-based animations.

Usage (in app.py):
    from utils.scroll_effects import inject_scroll_effects
    inject_scroll_effects()

Notes / limitations:
- Streamlit renders components inside an iframe when using `components.html`. This injector
  uses a lightweight approach that will run inside the Streamlit app page, but depending on
  how Streamlit embeds content you might need to move the JS into the main page. If you host
  a standalone static site (or a React app), the JS here will work the same if included in the
  main document.
- The injector respects `prefers-reduced-motion` and will no-op when users request reduced motion.
- The code uses CDN-hosted libs (GSAP, ScrollTrigger, Lenis). If you need no-CDN deployment I can
  vendor them into the repo instead.
"""

from streamlit.components.v1 import html


def inject_scroll_effects(height: int = 0, disable_on_mobile: bool = True):
    """Inject scroll effects (Lenis + GSAP ScrollTrigger) into the page.

    height: height of the iframe used for injection. Use 0 or a small value (e.g., 1)
            to make the embedded iframe minimal. The scripts still run in the context of
            the iframe.
    disable_on_mobile: when True, the initializer will scale down Lenis intensity on small screens.
    """

    # The HTML below injects styles and scripts. It:
    #  - loads GSAP + ScrollTrigger and Lenis via CDN
    #  - checks prefers-reduced-motion and aborts if present
    #  - initializes Lenis and wires its RAF to ScrollTrigger.update()
    #  - sets up a generic reveal animation for elements with class `reveal` using ScrollTrigger
    #  - sets up video autoplay/pause for <video data-autoplay-on-scroll> via ScrollTrigger callbacks
    #  - handles resize and page unload cleanup

    html_content = f"""
<style>
/* Helpful utility classes for usage in your templates/Streamlit components */
.reveal {{
  opacity: 0;
  transform: translateY(40px);
  will-change: transform, opacity;
}}

/* Optional: utility to mark videos that should autoplay/pause when scrolled into view */
[data-autoplay-on-scroll] {{
  /* keep default video rendering, nothing required here */
}}
</style>

<!-- Load libraries -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/ScrollTrigger.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@studio-freight/lenis@1.0.32/bundled/lenis.min.js"></script>

<script>
(function(){
  // Respect prefers-reduced-motion — DO NOT initialise smooth/animated behavior if user prefers reduced motion
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) {
    console.log('Reduced motion requested — skipping Lenis/GSAP scroll-inits.');
    return;
  }

  // Guard: Ensure gsap & ScrollTrigger & Lenis are available
  if (typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined' || typeof Lenis === 'undefined') {
    console.warn('GSAP / ScrollTrigger / Lenis not available. Scroll effects not initialised.');
    return;
  }

  // Register plugin
  gsap.registerPlugin(ScrollTrigger);

  // Create Lenis instance — smooth scrolling
  const lenis = new Lenis({
    duration: 1.2,
    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)), // gentle ease
    smooth: true,
    direction: 'vertical',
    gestureDirection: 'vertical',
    touchMultiplier: 2,
    wheelMultiplier: 1,
    infinite: false,
  });

  // If on small screens reduce intensity or disable
  const isSmall = window.matchMedia && window.matchMedia('(max-width: 640px)').matches;
  if (isSmall) {
    // reduce Lenis smoothing on small devices to avoid input lag
    lenis.options.duration = 0.8;
    lenis.options.smooth = true;
  }

  // hook Lenis RAF with ScrollTrigger update
  function raf(time) {
    lenis.raf(time);
    // Sync ScrollTrigger — update position-based triggers
    ScrollTrigger.update();
    requestAnimationFrame(raf);
  }
  requestAnimationFrame(raf);

  // Convenience: expose lenis for debugging
  window._lenis = lenis;

  // Generic reveal animation for elements with .reveal
  // Fade + slight upward translate when entering viewport. Trigger once.
  function initRevealAnimations() {
    // set immediate styles to avoid FOUC
    document.querySelectorAll('.reveal').forEach(el => {
      // Inline style fallback: ensure elements start hidden when JS runs
      el.style.opacity = el.style.opacity || 0;
      el.style.transform = el.style.transform || 'translateY(40px)';
      el.style.willChange = 'transform, opacity';
    });

    gsap.utils.toArray('.reveal').forEach(el => {
      gsap.fromTo(el, {
        y: 40,
        opacity: 0,
      }, {
        y: 0,
        opacity: 1,
        duration: 0.9,
        ease: 'power3.out',
        overwrite: true,
        scrollTrigger: {
          trigger: el,
          start: 'top 80%',
          toggleActions: 'play none none none',
          once: true,
        }
      });
    });
  }

  // Video autoplay/pause handling using ScrollTrigger callbacks
  function initVideoScrollTriggers() {
    const vids = document.querySelectorAll('video[data-autoplay-on-scroll]');
    vids.forEach((video) => {
      // Ensure videos are muted (required by many browsers for autoplay)
      try { video.muted = true; } catch(e) {}

      ScrollTrigger.create({
        trigger: video,
        start: 'top center',
        end: 'bottom center',
        onEnter: () => { try { video.play(); } catch(e) {} },
        onEnterBack: () => { try { video.play(); } catch(e) {} },
        onLeave: () => { try { video.pause(); } catch(e) {} },
        onLeaveBack: () => { try { video.pause(); } catch(e) {} },
      });
    });
  }

  // Initialise
  initRevealAnimations();
  initVideoScrollTriggers();

  // Refresh ScrollTrigger on resize and when content changes
  let resizeTimeout;
  function safeRefresh() {
    clearTimeout(resizeTimeout);
    resizeTimeout = setTimeout(() => {
      try { ScrollTrigger.refresh(); } catch(e) { console.warn('ScrollTrigger.refresh failed', e); }
    }, 120);
  }
  window.addEventListener('resize', safeRefresh);

  // If your app is an SPA, you must call ScrollTrigger.getAll().forEach(t => t.kill()) on route change
  // and re-run initRevealAnimations / initVideoScrollTriggers. Here we attempt a cleanup on unload.
  window.addEventListener('beforeunload', () => {
    try {
      ScrollTrigger.getAll().forEach(t => t.kill());
    } catch(e) {}
    try { if (lenis && lenis.destroy) lenis.destroy(); } catch(e) {}
  });

  // Expose a helper to re-run initialisers (useful after dynamic content changes)
  window._initScrollEffects = function() {
    try {
      initRevealAnimations();
      initVideoScrollTriggers();
      safeRefresh();
    } catch(e) { console.warn('Re-init scroll effects failed', e); }
  };

  console.log('Lenis + GSAP ScrollTrigger: initialised');
})();
</script>
"""

    # Render into Streamlit. Use minimal height so visual layout isn't affected.
    html(html_content, height=height)

*** Begin Patch
*** Update File: app.py
@@
-from models.pdf_generator import generate_allocation_pdf
+from utils.pdf_generator import generate_allocation_pdf
+# Scroll/animation helpers
+from utils.scroll_effects import inject_scroll_effects
+from utils.ui_cards import render_glass_cards
@@
 st.markdown(f"""
 <div class="hero-banner">
   <h1>Personal Finance Optimiser</h1>
   <p>A clear, balanced route to your next financial milestone &nbsp;|&nbsp; Profile: <strong>{active_user.name}</strong> &nbsp;|&nbsp; Plan status: <strong>{result.status}</strong></p>
 </div>
 """, unsafe_allow_html=True)
+
+# Initialize smooth scrolling + scroll-triggered animations (Lenis + GSAP)
+inject_scroll_effects()
+
+# Render glass cards (they include the `reveal` class for scroll-reveal)
+render_glass_cards(
+    snapshot_text=f"Monthly surplus: ${result.monthly_surplus:,.0f} • Savings rate: {result.savings_rate_pct}%",
+    projection_text=f"Net worth in {projection_months}M: ${calculate_projected_wealth(active_user, result, months=projection_months):,.0f}",
+    height=320,
+)
*** End Patch

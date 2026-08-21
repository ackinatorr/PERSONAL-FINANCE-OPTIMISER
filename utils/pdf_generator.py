"""
utils/pdf_generator.py
======================

PDF Document Generator & Formatter for Personal Finance Optimiser.
Generates comprehensive, formatted PDF reports for Optimization Results,
including 5-branch allocations, TVM wealth projections, and scenario stress tests.
"""

import os
import sys
from datetime import datetime
from typing import Optional

# Ensure project root is in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import tempfile
from fpdf import FPDF
from models.engine import OptimizationResult, AdvancedOptimizationResult
from models.profile import UserProfile
from utils.currency import format_currency


class FinancialReportPDF(FPDF):
    def __init__(self, user_name: str):
        super().__init__()
        self.user_name = user_name
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        # Header banner
        self.set_fill_color(30, 41, 59) # Slate Dark Blue
        self.rect(0, 0, 210, 30, "F")
        
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 8)
        self.cell(0, 10, "PERSONAL FINANCE OPTIMISER REPORT", align="L", new_x="LMARGIN", new_y="NEXT")
        
        self.set_font("Helvetica", "", 10)
        self.set_text_color(203, 213, 225)
        self.set_xy(10, 18)
        self.cell(0, 5, f"Client: {self.user_name} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(12)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}} - Personal Finance Optimiser Engine (Private & Confidential)", align="C")

    def chapter_title(self, title: str):
        self.set_font("Helvetica", "B", 11)
        self.set_fill_color(241, 245, 249)
        self.set_text_color(15, 23, 42)
        self.cell(0, 8, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def metric_card(self, label: str, value: str, x: float, y: float, w: float = 42, h: float = 18):
        self.set_xy(x, y)
        self.set_fill_color(248, 250, 252)
        self.set_draw_color(226, 232, 240)
        self.rect(x, y, w, h, "DF")
        
        self.set_xy(x + 2, y + 2)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(100, 116, 139)
        self.cell(w - 4, 4, label, align="C")
        
        self.set_xy(x + 2, y + 8)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(15, 23, 42)
        self.cell(w - 4, 6, value, align="C")


def sanitize_text(text: str) -> str:
    """Removes non-latin1 characters / emojis for FPDF standard font compatibility."""
    return text.encode("ascii", "ignore").decode("ascii").strip()


def generate_pdf_report(
    profile: UserProfile,
    result: OptimizationResult,
    output_filename: str = "Financial_Optimization_Report.pdf",
) -> str:
    """
    Generates a formatted PDF report for the given UserProfile and OptimizationResult.
    Returns absolute path of generated PDF file.
    """
    pdf = FinancialReportPDF(user_name=sanitize_text(profile.name))
    pdf.alias_nb_pages()
    pdf.add_page()

    # ── 1. Executive Summary ──────────────────────────────────────────────────
    pdf.chapter_title("1. EXECUTIVE SUMMARY & FINANCIAL HEALTH")
    
    start_y = pdf.get_y()
    pdf.metric_card("Monthly Surplus", f"${result.monthly_surplus:,.0f}", 10, start_y)
    pdf.metric_card("Health Score", f"{result.financial_health_score}/100", 56, start_y)
    pdf.metric_card("Net Worth (12M)", f"${result.net_worth_projection_12m:,.0f}", 102, start_y)
    pdf.metric_card("Debt-to-Income", f"{result.debt_to_income_ratio:.1f}%", 148, start_y)
    
    pdf.set_y(start_y + 24)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(51, 65, 85)
    pdf.multi_cell(0, 5, f"Optimization Status: {sanitize_text(result.status)}\nRisk Profile: {profile.risk_constraint.title()}")
    pdf.ln(6)

    # ── 2. 5-Branch Unified Surplus Allocation ─────────────────────────────────
    pdf.chapter_title("2. UNIFIED 5-BRANCH SURPLUS ALLOCATION")
    
    # Table Header
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(30, 41, 59)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(50, 7, "Branch", border=1, fill=True)
    pdf.cell(70, 7, "Item / Target Name", border=1, fill=True)
    pdf.cell(40, 7, "Monthly Amount ($)", border=1, align="R", fill=True)
    pdf.cell(30, 7, "% Surplus", border=1, align="R", fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(15, 23, 42)
    
    branch_labels = {
        "emergency": "Emergency Reserve",
        "savings": "Savings",
        "investments": "Investments",
        "debts": "Debt Repayment",
        "goals": "Financial Goals",
    }
    
    if result.allocations:
        for b_key, b_label in branch_labels.items():
            b_dict = result.allocations.get(b_key, {})
            if not b_dict:
                continue
            for item_name, amt in b_dict.items():
                pct = (amt / result.monthly_surplus * 100) if result.monthly_surplus > 0 else 0.0
                pdf.cell(50, 6, b_label, border=1)
                pdf.cell(70, 6, sanitize_text(item_name), border=1)
                pdf.cell(40, 6, f"${amt:,.2f}", border=1, align="R")
                pdf.cell(30, 6, f"{pct:.1f}%", border=1, align="R", new_x="LMARGIN", new_y="NEXT")
    else:
        # Fallback flat allocations
        if result.emergency_fund_contribution > 0:
            pct = (result.emergency_fund_contribution / result.monthly_surplus * 100) if result.monthly_surplus > 0 else 0.0
            pdf.cell(50, 6, "Emergency Reserve", border=1)
            pdf.cell(70, 6, "Safety Cash Reserve", border=1)
            pdf.cell(40, 6, f"${result.emergency_fund_contribution:,.2f}", border=1, align="R")
            pdf.cell(30, 6, f"{pct:.1f}%", border=1, align="R", new_x="LMARGIN", new_y="NEXT")
        for d_name, d_amt in result.debt_allocations.items():
            pct = (d_amt / result.monthly_surplus * 100) if result.monthly_surplus > 0 else 0.0
            pdf.cell(50, 6, "Debt Repayment", border=1)
            pdf.cell(70, 6, sanitize_text(d_name), border=1)
            pdf.cell(40, 6, f"${d_amt:,.2f}", border=1, align="R")
            pdf.cell(30, 6, f"{pct:.1f}%", border=1, align="R", new_x="LMARGIN", new_y="NEXT")
        for a_name, a_amt in result.asset_allocations.items():
            pct = (a_amt / result.monthly_surplus * 100) if result.monthly_surplus > 0 else 0.0
            pdf.cell(50, 6, "Investments", border=1)
            pdf.cell(70, 6, sanitize_text(a_name), border=1)
            pdf.cell(40, 6, f"${a_amt:,.2f}", border=1, align="R")
            pdf.cell(30, 6, f"{pct:.1f}%", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)

    # ── 3. TVM 12-Month Projection Summary ───────────────────────────────────
    pdf.chapter_title("3. 12-MONTH TVM WEALTH TRAJECTORY")
    
    if result.projection_series:
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_fill_color(226, 232, 240)
        pdf.cell(30, 6, "Month", border=1, fill=True, align="C")
        pdf.cell(60, 6, "Projected Net Worth ($)", border=1, fill=True, align="R")
        pdf.cell(100, 6, "Net Worth Growth Indicator", border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 8)
        base_nw = result.projection_series.get(0, 0.0)
        for m, nw in result.projection_series.items():
            diff = nw - base_nw
            sign = "+" if diff >= 0 else ""
            pdf.cell(30, 5, f"Month {m}", border=1, align="C")
            pdf.cell(60, 5, f"${nw:,.2f}", border=1, align="R")
            pdf.cell(100, 5, f" {sign}${diff:,.2f} from initial", border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)

    # ── 4. AI Alerts & Insights ───────────────────────────────────────────────
    if result.alerts:
        pdf.chapter_title("4. SYSTEM ALERTS & INSIGHTS")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(180, 83, 9)
        for alert in result.alerts:
            pdf.cell(10, 6, "[!]", align="C")
            pdf.multi_cell(0, 6, sanitize_text(alert))
            pdf.ln(1)

    abs_path = os.path.abspath(output_filename)
    pdf.output(abs_path)
    return abs_path


def generate_allocation_pdf(profile_or_result, result=None, months: int = 12, currency: str = "USD") -> bytes:
    """
    Generates PDF bytes for an OptimizationResult or UserProfile
    and returns raw bytes suitable for Streamlit st.download_button.
    Handles flexible argument signatures:
      generate_allocation_pdf(user_profile, opt_result, months=12)
      generate_allocation_pdf(opt_result, currency="USD")
    """
    if isinstance(profile_or_result, UserProfile) and result is not None:
        user_profile = profile_or_result
        opt_result = result
    elif isinstance(profile_or_result, (OptimizationResult, AdvancedOptimizationResult)):
        opt_result = profile_or_result
        user_profile = None
    else:
        opt_result = result or profile_or_result
        user_profile = profile_or_result if isinstance(profile_or_result, UserProfile) else None

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Header
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, text="Personal Finance Optimization Report", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    
    # Profile & Status
    user_name = user_profile.name if user_profile else getattr(opt_result, "user_name", "User Profile")
    status = getattr(opt_result, "status", "Optimal")
    surplus = getattr(opt_result, "adjusted_surplus", getattr(opt_result, "monthly_surplus", 0.0))
    
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, text=f"Profile: {sanitize_text(user_name)}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 10, text=f"Engine Status: {sanitize_text(status)}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, text=f"Projection Horizon: {months} Months", new_x="LMARGIN", new_y="NEXT")
    pdf_money = lambda amount: sanitize_text(format_currency(amount, currency, 2).replace("₹", "INR "))
    pdf.cell(0, 10, text=f"Adjusted Monthly Surplus: {pdf_money(surplus)}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    # Allocations Section
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, text="Recommended Allocations", new_x="LMARGIN", new_y="NEXT")
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    pdf.set_font("Helvetica", "", 12)
    
    allocations = getattr(opt_result, "allocations", {})
    if allocations:
        for category, items in allocations.items():
            if items:
                pdf.set_font("Helvetica", "B", 12)
                pdf.cell(0, 10, text=f"{category.capitalize()} Strategy:", new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("Helvetica", "", 12)
                
                for item_name, amount in items.items():
                    pdf.cell(0, 10, text=f"  - {sanitize_text(item_name)}: {pdf_money(amount)}", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(2)

    # Return PDF bytes directly for Streamlit download_button
    return bytes(pdf.output())


if __name__ == "__main__":
    from utils.db_manager import init_db, seed_db_from_json, get_user_profile
    from utils.optimizer import run_optimization

    init_db()
    seed_db_from_json("data/mock_personas.json")
    profile = get_user_profile("Persona A - Debt Heavyweight")
    if profile:
        res = run_optimization(profile)
        pdf_path = generate_pdf_report(profile, res, "Financial_Optimization_Report.pdf")
        print(f"[OK] PDF Report successfully generated at: {pdf_path}")

from utils.db_manager import seed_db_from_json, get_user_profile
from utils.optimizer import run_all
from utils.visuals import show_dashboard
from models.profile import UserProfile
import json
import sys

# Fix Unicode output on Windows
sys.stdout.reconfigure(encoding='utf-8')

PERSONAS = [
    "Persona A - Debt Heavyweight",
    "Persona B - Volatile Freelancer",
    "Aarav - Aggressive Saver",
]

def main():
    print("=== Personal Finance Optimiser ===\n")

    # Step 1: Seed local private DB from JSON (no-op if already seeded)
    seed_db_from_json("data/mock_personas.json")

    # Step 2: Load all personas from private local DB
    profiles = []
    for name in PERSONAS:
        p = get_user_profile(name)
        if p:
            profiles.append(p)
            print(f"[OK] Loaded: {p.name}")
        else:
            print(f"[!!] Profile not found: {name}")

    if not profiles:
        print("No profiles found. Exiting.")
        return

    # Step 3: Run optimization engine on all personas
    print("\n[*] Running optimization engine...")
    results = run_all(profiles)

    # Step 4: Print quick summary to console
    print("\n--- Optimization Results ---")
    for res in results:
        print(f"\n>> {res.user_name}")
        print(f"   Monthly Surplus : ${res.monthly_surplus:,.0f}")
        print(f"   Health Score    : {res.financial_health_score}/100")
        print(f"   Net Worth (12m) : ${res.net_worth_projection_12m:,.0f}")
        if res.goal_progress_pct:
            print(f"   Goal Progress   : {res.goal_progress_pct}%")
        if res.alerts:
            for alert in res.alerts:
                print(f"   >> {alert}")

    # Step 5: Launch interactive dashboard
    print("\n[*] Launching interactive dashboard...")
    show_dashboard(results)

if __name__ == "__main__":
    main()





from utils.db_manager import seed_db_from_json, get_user_profile, save_user_profile

def main():
    print("=== Private Local DBMS Initializing ===")
    # Initialize & seed local SQLite database privately
    seed_db_from_json("data/mock_personas.json")
    
    print("\n--- Querying 'Aarav - Aggressive Saver' from private local DB ---")
    user = get_user_profile("Aarav - Aggressive Saver")
    if user:
        print(f"Name: {user.name}")
        print(f"Assets: {user.assets}")
        print(f"Risk Profile: {user.risk_constraint}")
        print(f"Goals: {user.goals}")
    
    print("\n--- Simulating AI Advice Application (Private Update) ---")
    print("Applying AI suggestion: Adding $500 monthly investment return & updating emergency reserve target...")
    
    # Private update to database
    user.assets["high_yield_savings"] = 5000.0
    user.expected_returns["high_yield_savings"] = 0.05
    save_user_profile(user)
    
    # Re-verify private persistence
    updated_user = get_user_profile("Aarav - Aggressive Saver")
    print("\n--- Re-queried Updated Profile from Private DB ---")
    print(f"Updated Assets: {updated_user.assets}")

if __name__ == "__main__":
    main()



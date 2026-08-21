import json
from typing import List
from models.profile import UserProfile

def load_personas(file_path: str = "data/mock_personas.json") -> List[UserProfile]:
    with open(file_path, "r") as f:
        data = json.load(f)
    return [UserProfile(**item) for item in data]

def main():
    print("Loading financial personas from data/mock_personas.json...")
    personas = load_personas()
    
    for idx, persona in enumerate(personas, start=1):
        total_income = sum(persona.income.values())
        total_expenses = sum(persona.expenses.values())
        net_surplus = total_income - total_expenses
        total_assets = sum(persona.assets.values())
        total_liabilities = sum(persona.liabilities.values())
        
        print(f"\n--- Persona {idx}: {persona.name} ---")
        print(f"Risk Profile: {persona.risk_constraint.upper()}")
        print(f"Monthly Income:   ${total_income:,.2f}")
        print(f"Monthly Expenses: ${total_expenses:,.2f}")
        print(f"Net Monthly Flow: ${net_surplus:,.2f}")
        print(f"Total Assets:     ${total_assets:,.2f}")
        print(f"Total Debt:       ${total_liabilities:,.2f}")
        print("Goals:")
        for g_name, goal in persona.goals.items():
            print(f"  - {g_name}: Target ${goal.target_amount:,.2f} by {goal.deadline}")

if __name__ == "__main__":
    main()

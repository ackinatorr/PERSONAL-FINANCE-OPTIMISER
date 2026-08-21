import json
from models.profile import UserProfile

def load_profiles(filepath: str):
    with open(filepath, 'r') as file:
        data = json.load(file)
        
    profiles = []
    for item in data:
        # Pydantic automatically validates the data and parses the date strings
        profile = UserProfile(**item)
        profiles.append(profile)
        
    return profiles

if __name__ == "__main__":
    print("Loading test personas...\n")
    user_profiles = load_profiles('data/mock_personas.json')
    
    for user in user_profiles:
        print(f"--- {user.name} ---")
        print(f"Total Income Streams: {len(user.income)}")
        print(f"Primary Goal: {list(user.goals.keys())[0]} by {list(user.goals.values())[0].deadline}")
        print(f"Risk Profile: {user.risk_constraint}\n")
        
    print("Sanity check complete. Ready for optimization engine.")


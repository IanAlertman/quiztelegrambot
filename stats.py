import json, os
FILE = "stats.json"

def save_stats(user_id, answers):
    data = load_stats()
    data[str(user_id)] = answers
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)

def load_stats():
    if not os.path.exists(FILE):
        return {}
    with open(FILE, "r", encoding="utf-8") as f:
        return json.load(f)

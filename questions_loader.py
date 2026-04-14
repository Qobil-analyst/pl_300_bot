import json
import random

import database

def get_all_questions():
    try:
        with open('questions.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def get_daily_questions(user_id, limit=50):
    all_qs = get_all_questions()
    if not all_qs:
        return []
    
    # Filter out asked questions
    asked_ids = set(database.get_user_history(user_id))
    new_qs = [q for q in all_qs if q.get("id") not in asked_ids]
    
    if not new_qs:
        return [] # No more new questions
        
    if len(new_qs) <= limit:
        return random.sample(new_qs, len(new_qs))
    return random.sample(new_qs, limit)

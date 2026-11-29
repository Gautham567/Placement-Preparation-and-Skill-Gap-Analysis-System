"""Topic-wise preparation plan generator (Member A)."""
from modules.skills import analyse_skills
from modules.validators import validate_number

TOPICS = {
    "aptitude": ["Percentages and ratios", "Time, speed and distance", "Number series", "Logical reasoning"],
    "coding": ["Arrays and strings", "Recursion", "Sorting and searching", "Complexity analysis"],
    "technical": ["DBMS and SQL", "Operating systems", "Computer networks", "OOP concepts"],
    "hr": ["Self introduction", "STAR method stories", "Strengths and weaknesses", "Company research"],
}

BASE_WEIGHT = 0.5  # even strong areas get some revision time


def allocate_hours(analysis, total_hours):
    """Split total_hours across categories in proportion to gap + BASE_WEIGHT."""
    weights = {row["category"]: row["gap"] + BASE_WEIGHT for row in analysis}
    total_weight = sum(weights.values())
    return {cat: round(total_hours * w / total_weight, 1) for cat, w in weights.items()}


def generate_plan(ratings, days, hours_per_day):
    """Build a plan: validated inputs in, structured dict out."""
    days = validate_number(days, "Days", 1, 365)
    hours_per_day = validate_number(hours_per_day, "Hours per day", 0.5, 12)
    analysis = analyse_skills(ratings)
    total_hours = days * hours_per_day
    allocation = allocate_hours(analysis, total_hours)

    entries = []
    for row in analysis:
        category = row["category"]
        topics = TOPICS[category]
        entries.append({
            "category": category,
            "priority": row["priority"],
            "hours": allocation[category],
            "hours_per_topic": round(allocation[category] / len(topics), 1),
            "topics": topics,
        })
    return {"total_hours": round(total_hours, 1), "entries": entries}

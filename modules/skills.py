"""Skill assessment and gap analysis (Member A)."""
from modules.validators import CATEGORIES, ValidationError, validate_rating

TARGET_LEVEL = 4  # the rating we want students to reach in every category


def validate_ratings(ratings):
    """Check that every category has a valid 1-5 rating."""
    if not isinstance(ratings, dict):
        raise ValidationError("Ratings must be provided as a dictionary.")
    missing = [c for c in CATEGORIES if c not in ratings]
    if missing:
        raise ValidationError("Missing ratings for: " + ", ".join(missing) + ".")
    return {c: validate_rating(ratings[c]) for c in CATEGORIES}


def calculate_gap(rating, target=TARGET_LEVEL):
    """Gap is how far below the target a rating is (never negative)."""
    return max(0, target - rating)


def classify_priority(gap):
    if gap == 0:
        return "On track"
    if gap == 1:
        return "Medium"
    return "High"


def analyse_skills(ratings):
    """Return a list of dicts sorted with the biggest gap first."""
    clean = validate_ratings(ratings)
    rows = []
    for category in CATEGORIES:
        gap = calculate_gap(clean[category])
        rows.append({
            "category": category,
            "rating": clean[category],
            "gap": gap,
            "priority": classify_priority(gap),
        })
    return sorted(rows, key=lambda row: -row["gap"])

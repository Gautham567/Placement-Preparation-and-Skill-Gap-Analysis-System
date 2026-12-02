"""Mock interview prompts + structured AI prompt builder (Member B)."""
import random

from modules.validators import ValidationError, validate_category

INTERVIEW_CATEGORIES = ("coding", "technical", "hr")

PROMPTS = {
    "coding": [
        "Reverse a string without using built-in reverse functions. Explain the complexity.",
        "Find the second largest number in a list.",
        "Check whether a string is a palindrome.",
        "Explain how you would detect a duplicate in an array.",
    ],
    "technical": [
        "Explain the difference between a process and a thread.",
        "What is normalisation in a database?",
        "Describe what happens when you type a URL in a browser.",
        "What are the four pillars of OOP? Give an example of each.",
    ],
    "hr": [
        "Tell me about yourself.",
        "Describe a time you handled a conflict in a team.",
        "Where do you see yourself in five years?",
        "Why should we hire you?",
    ],
}


def validate_interview_category(category):
    category = validate_category(category)
    if category not in INTERVIEW_CATEGORIES:
        raise ValidationError("Mock interviews are available for: " + ", ".join(INTERVIEW_CATEGORIES) + ".")
    return category


def get_prompts(category, count=3, seed=None):
    category = validate_interview_category(category)
    pool = PROMPTS[category]
    return random.Random(seed).sample(pool, max(1, min(int(count), len(pool))))


def build_ai_prompt(role, category):
    """A structured prompt students can paste into an AI assistant."""
    category = validate_interview_category(category)
    role = (role or "").strip()[:60]
    if not role:
        raise ValidationError("Role cannot be empty.")
    return (
        f"Role: You are a strict but fair {category} interviewer.\n"
        f"Context: I am a student preparing for a {role} placement.\n"
        "Task: Ask me ONE question at a time, wait for my answer, then give feedback.\n"
        "Format: Score each answer out of 10, list one strength and one improvement.\n"
        "Constraints: Keep questions at fresher level. Do not reveal model answers until I ask."
    )

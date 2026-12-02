"""Quiz loading, selection and scoring (Member B)."""
import json
import random
from pathlib import Path

from modules.validators import ValidationError, validate_category, validate_number

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "questions.json"
REQUIRED_KEYS = {"id", "category", "question", "options", "answer"}
QUIZ_QUESTION_COUNT = 10


def load_questions(path=DEFAULT_PATH):
    """Read and validate the question bank. Raises FileNotFoundError / ValueError."""
    with open(path, encoding="utf-8") as handle:
        try:
            data = json.load(handle)
        except json.JSONDecodeError:
            raise ValueError("Question file is not valid JSON.")
    if not isinstance(data, list):
        raise ValueError("Question file must contain a list.")
    for item in data:
        if not isinstance(item, dict) or not REQUIRED_KEYS.issubset(item):
            raise ValueError("Every question needs: " + ", ".join(sorted(REQUIRED_KEYS)))
        if not isinstance(item["options"], list) or not 0 <= item["answer"] < len(item["options"]):
            raise ValueError(f"Question {item['id']} has an invalid answer index.")
    return data


def get_quiz(category, count, questions, seed=None):
    """Pick `count` random questions of a category (seed makes it repeatable)."""
    category = validate_category(category)
    count = int(validate_number(count, "Question count", 1, 50))
    pool = [q for q in questions if q["category"] == category]
    if not pool:
        raise ValidationError(f"No questions available for {category}.")
    return random.Random(seed).sample(pool, min(count, len(pool)))


def get_questions_by_ids(questions, ids, category=None):
    """Return questions for the given ids, in order, ignoring unknown ids."""
    lookup = {q["id"]: q for q in questions}
    found = [lookup[i] for i in ids if i in lookup]
    if category:
        found = [q for q in found if q["category"] == category]
    return found


def _to_index(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def score_quiz(questions, answers):
    """Compare answers (id -> chosen option index) with the correct ones."""
    details = []
    score = 0
    for q in questions:
        chosen = _to_index(answers.get(q["id"]))
        correct = chosen == q["answer"]
        score += correct
        details.append({
            "question": q["question"],
            "correct": correct,
            "your_answer": q["options"][chosen] if chosen is not None and 0 <= chosen < len(q["options"]) else "No answer",
            "correct_answer": q["options"][q["answer"]],
        })
    total = len(questions)
    percentage = round(100 * score / total, 1) if total else 0.0
    return {"score": score, "total": total, "percentage": percentage, "details": details}

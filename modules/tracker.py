"""Store and load practice results in a JSON file (Member B)."""
import json
from datetime import datetime
from pathlib import Path

from modules.validators import ValidationError, validate_category


def load_results(path):
    """Return the saved results list ([] if the file does not exist yet)."""
    file = Path(path)
    if not file.exists():
        return []
    text = file.read_text(encoding="utf-8").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("Results file is corrupted.")
    if not isinstance(data, list):
        raise ValueError("Results file must contain a list.")
    return data


def log_result(category, score, total, path, when=None, user=None):
    """Validate and append one practice result. Returns the saved entry."""
    category = validate_category(category)
    if not isinstance(score, int) or not isinstance(total, int):
        raise ValidationError("Score and total must be whole numbers.")
    if total <= 0 or not 0 <= score <= total:
        raise ValidationError("Score must be between 0 and total, and total must be above 0.")
    entry = {
        "category": category,
        "score": score,
        "total": total,
        "percentage": round(100 * score / total, 1),
        "date": (when or datetime.now()).isoformat(timespec="seconds"),
    }
    if user:
        entry["user"] = user.strip().lower()
    results = load_results(path)
    results.append(entry)
    file = Path(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return entry

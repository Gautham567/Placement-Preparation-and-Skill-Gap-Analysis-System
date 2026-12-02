"""Progress report calculations (Member B)."""
from modules.validators import CATEGORIES


def trend(percentages):
    if len(percentages) < 2:
        return "not enough data"
    difference = percentages[-1] - percentages[0]
    if difference > 5:
        return "improving"
    if difference < -5:
        return "declining"
    return "steady"


def summarise(results):
    """Per-category attempts, average, latest score and trend."""
    categories = {}
    for category in CATEGORIES:
        values = [r["percentage"] for r in results if r.get("category") == category]
        if values:
            categories[category] = {
                "attempts": len(values),
                "average": round(sum(values) / len(values), 1),
                "latest": values[-1],
                "trend": trend(values),
                "history": values,
            }
        else:
            categories[category] = {"attempts": 0, "average": 0.0, "latest": None, "trend": "no data", "history": []}
    every = [r["percentage"] for r in results if r.get("category") in CATEGORIES]
    attempted = {c: d for c, d in categories.items() if d["attempts"]}
    return {
        "categories": categories,
        "overall_average": round(sum(every) / len(every), 1) if every else 0.0,
        "weakest": min(attempted, key=lambda c: attempted[c]["average"]) if attempted else None,
    }

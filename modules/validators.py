"""Reusable input validation helpers (Member A)."""

CATEGORIES = ("aptitude", "coding", "technical", "hr")


class ValidationError(ValueError):
    """Raised when user input is missing or invalid."""


def validate_category(category):
    """Return a clean, lower-case category or raise ValidationError."""
    if not isinstance(category, str):
        raise ValidationError("Category must be text.")
    cleaned = category.strip().lower()
    if cleaned not in CATEGORIES:
        raise ValidationError("Category must be one of: " + ", ".join(CATEGORIES) + ".")
    return cleaned


def validate_rating(value):
    """Accept a whole number from 1 to 5 (ints, floats like 3.0, or '3')."""
    if isinstance(value, bool):
        raise ValidationError("Rating must be a whole number from 1 to 5.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError("Rating must be a whole number from 1 to 5.")
    if not number.is_integer():
        raise ValidationError("Rating must be a whole number from 1 to 5.")
    number = int(number)
    if not 1 <= number <= 5:
        raise ValidationError("Rating must be between 1 and 5.")
    return number


def validate_number(value, name, minimum, maximum):
    """Return value as float if it lies between minimum and maximum."""
    if isinstance(value, bool):
        raise ValidationError(f"{name} must be a number.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{name} must be a number.")
    if number != number or number in (float("inf"), float("-inf")):
        raise ValidationError(f"{name} must be a real number.")
    if not minimum <= number <= maximum:
        raise ValidationError(f"{name} must be between {minimum} and {maximum}.")
    return number

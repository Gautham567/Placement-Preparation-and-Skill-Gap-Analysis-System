import pytest
from modules.validators import ValidationError, validate_category, validate_number, validate_rating


@pytest.mark.parametrize("value,expected", [(1, 1), (5, 5), ("3", 3), (4.0, 4), (" 2 ", 2)])
def test_valid_ratings(value, expected):
    assert validate_rating(value) == expected


@pytest.mark.parametrize("value", [0, 6, -1, "abc", None, 3.5, True, "", float("nan")])
def test_invalid_ratings(value):
    with pytest.raises(ValidationError):
        validate_rating(value)


def test_category_is_cleaned():
    assert validate_category("  HR ") == "hr"


@pytest.mark.parametrize("value", ["math", "", None, 5])
def test_invalid_category(value):
    with pytest.raises(ValidationError):
        validate_category(value)


def test_number_boundaries():
    assert validate_number(1, "Days", 1, 365) == 1
    assert validate_number("365", "Days", 1, 365) == 365
    for bad in (0, 366, "x", None, float("inf")):
        with pytest.raises(ValidationError):
            validate_number(bad, "Days", 1, 365)

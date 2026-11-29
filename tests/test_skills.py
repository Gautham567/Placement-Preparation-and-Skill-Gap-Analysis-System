import pytest
from modules.skills import analyse_skills, calculate_gap, classify_priority
from modules.validators import ValidationError


def test_calculate_gap():
    assert calculate_gap(1) == 3
    assert calculate_gap(4) == 0
    assert calculate_gap(5) == 0  # never negative


def test_priority_labels():
    assert classify_priority(0) == "On track"
    assert classify_priority(1) == "Medium"
    assert classify_priority(3) == "High"


def test_analysis_sorted_by_gap():
    rows = analyse_skills({"aptitude": 5, "coding": 1, "technical": 3, "hr": 4})
    assert rows[0]["category"] == "coding"
    assert rows[0]["priority"] == "High"
    assert [r["gap"] for r in rows] == sorted([r["gap"] for r in rows], reverse=True)


def test_missing_category_rejected():
    with pytest.raises(ValidationError):
        analyse_skills({"aptitude": 3, "coding": 3})


def test_bad_rating_rejected():
    with pytest.raises(ValidationError):
        analyse_skills({"aptitude": 3, "coding": 9, "technical": 3, "hr": 3})


def test_non_dict_rejected():
    with pytest.raises(ValidationError):
        analyse_skills([1, 2, 3, 4])

import pytest
from modules.planner import generate_plan
from modules.validators import ValidationError

RATINGS = {"aptitude": 2, "coding": 1, "technical": 3, "hr": 5}


def test_hours_add_up():
    plan = generate_plan(RATINGS, 10, 2)
    assert plan["total_hours"] == 20
    assert sum(e["hours"] for e in plan["entries"]) == pytest.approx(20, abs=0.3)


def test_weakest_gets_most_hours():
    plan = generate_plan(RATINGS, 10, 2)
    assert plan["entries"][0]["category"] == "coding"
    assert plan["entries"][0]["hours"] == max(e["hours"] for e in plan["entries"])


def test_strong_student_still_gets_revision_time():
    plan = generate_plan({"aptitude": 5, "coding": 5, "technical": 5, "hr": 5}, 10, 2)
    assert all(e["hours"] > 0 for e in plan["entries"])


def test_boundaries_accepted():
    assert generate_plan(RATINGS, 1, 0.5)["total_hours"] == 0.5
    assert generate_plan(RATINGS, 365, 12)["total_hours"] == 4380


@pytest.mark.parametrize("days,hours", [(0, 2), (366, 2), (10, 0), (10, 13), ("abc", 2), (10, None)])
def test_invalid_inputs(days, hours):
    with pytest.raises(ValidationError):
        generate_plan(RATINGS, days, hours)

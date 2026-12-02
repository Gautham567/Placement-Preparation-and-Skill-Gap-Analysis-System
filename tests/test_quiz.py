import json
import pytest
from modules.quiz import get_questions_by_ids, get_quiz, load_questions, score_quiz
from modules.validators import ValidationError


@pytest.fixture
def bank():
    return load_questions()


def test_question_bank_loads(bank):
    assert len(bank) == 80
    for category in ("aptitude", "coding", "technical", "hr"):
        assert len([q for q in bank if q["category"] == category]) == 20


def test_ids_are_unique(bank):
    ids = [q["id"] for q in bank]
    assert len(ids) == len(set(ids))


def test_get_quiz_count_and_seed(bank):
    first = get_quiz("coding", 10, bank, seed=1)
    assert len(first) == 10
    assert len({q["id"] for q in first}) == 10
    assert all(q["category"] == "coding" for q in first)
    assert first == get_quiz("coding", 10, bank, seed=1)
    second = get_quiz("coding", 10, bank, seed=2)
    assert [q["id"] for q in first] != [q["id"] for q in second]


def test_count_larger_than_pool_returns_all(bank):
    assert len(get_quiz("hr", 50, bank)) == 20


def test_invalid_quiz_requests(bank):
    with pytest.raises(ValidationError):
        get_quiz("maths", 3, bank)
    with pytest.raises(ValidationError):
        get_quiz("hr", 0, bank)


def test_scoring(bank):
    questions = get_questions_by_ids(bank, ["apt1", "apt2", "apt3"])
    perfect = score_quiz(questions, {"apt1": "1", "apt2": 2, "apt3": "2"})
    assert (perfect["score"], perfect["percentage"]) == (3, 100.0)
    none = score_quiz(questions, {"apt1": "0", "apt2": "abc"})
    assert none["score"] == 0
    assert none["details"][1]["your_answer"] == "No answer"
    assert none["details"][2]["your_answer"] == "No answer"


def test_empty_quiz_scores_zero():
    assert score_quiz([], {})["percentage"] == 0.0


def test_unknown_ids_ignored(bank):
    assert get_questions_by_ids(bank, ["nope", "hr1"])[0]["id"] == "hr1"


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_questions(tmp_path / "missing.json")


def test_bad_json_and_bad_structure(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError):
        load_questions(bad)
    wrong = tmp_path / "wrong.json"
    wrong.write_text(json.dumps([{"id": "x"}]), encoding="utf-8")
    with pytest.raises(ValueError):
        load_questions(wrong)

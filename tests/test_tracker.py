import pytest
from modules.tracker import load_results, log_result
from modules.validators import ValidationError


def test_missing_file_returns_empty(tmp_path):
    assert load_results(tmp_path / "none.json") == []


def test_log_and_load(tmp_path):
    path = tmp_path / "data" / "r.json"
    entry = log_result("coding", 3, 4, path)
    assert entry["percentage"] == 75.0
    log_result("hr", 4, 4, path)
    assert [r["category"] for r in load_results(path)] == ["coding", "hr"]


@pytest.mark.parametrize("category,score,total", [
    ("maths", 1, 2), ("hr", -1, 4), ("hr", 5, 4), ("hr", 1, 0), ("hr", "1", 4), ("hr", 1.5, 4),
])
def test_invalid_entries(tmp_path, category, score, total):
    with pytest.raises(ValidationError):
        log_result(category, score, total, tmp_path / "r.json")


def test_corrupted_file(tmp_path):
    path = tmp_path / "r.json"
    path.write_text("oops", encoding="utf-8")
    with pytest.raises(ValueError):
        load_results(path)
    path.write_text('{"a": 1}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_results(path)


def test_empty_file_is_ok(tmp_path):
    path = tmp_path / "r.json"
    path.write_text("", encoding="utf-8")
    assert load_results(path) == []

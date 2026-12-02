import pytest
from modules.interview import build_ai_prompt, get_prompts
from modules.validators import ValidationError


def test_prompts_count_and_seed():
    assert len(get_prompts("hr", 2, seed=3)) == 2
    assert get_prompts("hr", 2, seed=3) == get_prompts("hr", 2, seed=3)
    assert len(get_prompts("coding", 99)) == 4


def test_aptitude_not_available():
    with pytest.raises(ValidationError):
        get_prompts("aptitude")


def test_ai_prompt_has_structure():
    text = build_ai_prompt("Data Analyst", "technical")
    for label in ("Role:", "Context:", "Task:", "Format:", "Constraints:"):
        assert label in text
    assert "Data Analyst" in text


def test_empty_role_rejected():
    with pytest.raises(ValidationError):
        build_ai_prompt("   ", "hr")

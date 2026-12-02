import pytest
from modules.auth import (
    authenticate_user,
    get_user,
    load_users,
    register_user,
    save_user_assessment,
    validate_email,
)
from modules.validators import ValidationError


def test_register_and_authenticate(tmp_path):
    path = tmp_path / "users.json"
    user = register_user("  Student@College.edu ", "pass1234", path, name="Student")
    assert user["email"] == "student@college.edu"
    assert user["password_hash"] != "pass1234"

    users = load_users(path)
    assert len(users) == 1
    assert get_user("student@college.edu", path)["name"] == "Student"

    authed = authenticate_user("STUDENT@college.edu", "pass1234", path)
    assert authed["email"] == "student@college.edu"


def test_duplicate_email_rejected(tmp_path):
    path = tmp_path / "users.json"
    register_user("a@b.com", "secret12", path)
    with pytest.raises(ValidationError):
        register_user("A@B.com", "secret12", path)


@pytest.mark.parametrize("bad_email", ["", "not-an-email", "a@b", "@b.com", None])
def test_invalid_email_rejected(bad_email):
    with pytest.raises(ValidationError):
        validate_email(bad_email)


def test_invalid_password_and_mismatch(tmp_path):
    path = tmp_path / "users.json"
    with pytest.raises(ValidationError):
        register_user("a@b.com", "123", path)
    with pytest.raises(ValidationError):
        register_user("a@b.com", "secret12", path, confirm_password="different")


def test_wrong_login_rejected(tmp_path):
    path = tmp_path / "users.json"
    register_user("a@b.com", "secret12", path)
    with pytest.raises(ValidationError):
        authenticate_user("a@b.com", "wrongpass", path)
    with pytest.raises(ValidationError):
        authenticate_user("missing@b.com", "secret12", path)


def test_save_user_assessment(tmp_path):
    path = tmp_path / "users.json"
    register_user("a@b.com", "secret12", path)
    ratings = {"aptitude": 4, "coding": 2, "technical": 3, "hr": 5}
    updated = save_user_assessment("a@b.com", ratings, 20, 3, path)
    assert updated["ratings"] == ratings
    assert updated["days"] == "20"
    assert get_user("a@b.com", path)["hours"] == "3"

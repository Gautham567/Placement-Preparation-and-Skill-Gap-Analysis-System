"""User registration, authentication and saved account details."""
import json
import re
from datetime import datetime
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

from modules.validators import ValidationError

EMAIL_RE = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")


def validate_email(email):
    """Return a clean, lower-case email address or raise ValidationError."""
    if not isinstance(email, str):
        raise ValidationError("Please enter a valid email address.")
    cleaned = email.strip().lower()
    if not cleaned or len(cleaned) > 254 or not EMAIL_RE.match(cleaned):
        raise ValidationError("Please enter a valid email address.")
    return cleaned


def validate_password(password):
    """Ensure password is a string between 6 and 128 characters."""
    if not isinstance(password, str) or len(password) < 6 or len(password) > 128:
        raise ValidationError("Password must be between 6 and 128 characters.")
    return password


def validate_name(name):
    """Clean optional display name (max 60 characters)."""
    if name is None:
        return ""
    if not isinstance(name, str):
        raise ValidationError("Name must be text.")
    cleaned = name.strip()
    if len(cleaned) > 60:
        raise ValidationError("Name must be 60 characters or fewer.")
    return cleaned


def load_users(path):
    """Return the list of registered users ([] if the file does not exist yet)."""
    file = Path(path)
    if not file.exists():
        return []
    text = file.read_text(encoding="utf-8").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("Users file is corrupted.")
    if not isinstance(data, list):
        raise ValueError("Users file must contain a list.")
    return data


def _save_users(users, path):
    file = Path(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(users, indent=2), encoding="utf-8")


def get_user(email, path):
    """Find a user record by email, or return None."""
    if not isinstance(email, str) or not email.strip():
        return None
    cleaned = email.strip().lower()
    for user in load_users(path):
        if user.get("email") == cleaned:
            return user
    return None


def register_user(email, password, path, name="", confirm_password=None):
    """Validate and store a new user with a hashed password."""
    clean_email = validate_email(email)
    valid_password = validate_password(password)
    if confirm_password is not None and valid_password != confirm_password:
        raise ValidationError("Passwords do not match.")
    clean_name = validate_name(name)

    users = load_users(path)
    if any(u.get("email") == clean_email for u in users):
        raise ValidationError("An account with this email already exists.")

    record = {
        "email": clean_email,
        "name": clean_name or clean_email.split("@")[0],
        "password_hash": generate_password_hash(valid_password),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    users.append(record)
    _save_users(users, path)
    return record


def authenticate_user(email, password, path):
    """Verify email and password, returning the user dict or raising ValidationError."""
    clean_email = validate_email(email)
    if not isinstance(password, str) or not password:
        raise ValidationError("Please enter your password.")
    for user in load_users(path):
        if user.get("email") == clean_email:
            if check_password_hash(user.get("password_hash", ""), password):
                return user
            break
    raise ValidationError("Invalid email or password.")


def save_user_assessment(email, ratings, days, hours, path):
    """Persist the user's latest skill ratings and study preferences."""
    if not isinstance(email, str) or not email.strip():
        return None
    cleaned = email.strip().lower()
    users = load_users(path)
    for user in users:
        if user.get("email") == cleaned:
            user["ratings"] = dict(ratings)
            user["days"] = str(days)
            user["hours"] = str(hours)
            user["updated_at"] = datetime.now().isoformat(timespec="seconds")
            _save_users(users, path)
            return user
    return None

from werkzeug.security import check_password_hash, generate_password_hash

from .. import validators
from ..errors import DuplicateError, ValidationError
from ..repositories import user_repository

MIN_PASSWORD_LENGTH = 8


def register(username, password):
    username = validators.required_text(username, "Username", max_length=40).lower()
    if len(password or "") < MIN_PASSWORD_LENGTH:
        raise ValidationError(
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters.", "password"
        )
    if user_repository.find_by_username(username) is not None:
        raise DuplicateError("That username is taken.")
    return user_repository.insert(username, generate_password_hash(password))


def authenticate(username, password):
    """Return the user row, or None. Same message for both failure cases so we
    do not leak which usernames exist."""
    if not username or not password:
        return None
    user = user_repository.find_by_username(username.strip().lower())
    if user is None:
        return None
    if not check_password_hash(user["password_hash"], password):
        return None
    return user

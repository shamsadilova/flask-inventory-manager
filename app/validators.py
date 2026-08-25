"""Input cleaning + checking.

The web form and the JSON API both send strings, so everything here takes a
raw value and returns the parsed one (or raises ValidationError).
"""

import re

from .errors import ValidationError

SKU_PATTERN = re.compile(r"^[A-Z]{2}-\d{4}$")
MAX_NAME_LENGTH = 120
VALID_REASONS = ("Sale", "Purchase", "Return", "Damage", "Correction")


def required_text(value, field, max_length=MAX_NAME_LENGTH):
    if value is None:
        raise ValidationError(f"{field} is required.", field)
    text = str(value).strip()
    if not text:
        raise ValidationError(f"{field} is required.", field)
    if len(text) > max_length:
        raise ValidationError(f"{field} must be {max_length} characters or fewer.", field)
    return text


def optional_text(value, field, max_length=500):
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if len(text) > max_length:
        raise ValidationError(f"{field} must be {max_length} characters or fewer.", field)
    return text


def validate_sku(value):
    sku = required_text(value, "SKU", max_length=10).upper()
    if not SKU_PATTERN.match(sku):
        raise ValidationError("SKU must look like AB-1234.", "sku")
    return sku


def validate_price(value):
    try:
        price = float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        raise ValidationError("Unit price must be a number.", "unit_price")
    if price < 0:
        raise ValidationError("Unit price cannot be negative.", "unit_price")
    if price > 1_000_000:
        raise ValidationError("Unit price looks wrong (over 1.000.000).", "unit_price")
    return round(price, 2)


def validate_int(value, field, minimum=0, maximum=1_000_000):
    if value is None or str(value).strip() == "":
        raise ValidationError(f"{field} is required.", field)
    try:
        number = int(str(value).strip())
    except ValueError:
        raise ValidationError(f"{field} must be a whole number.", field)
    if number < minimum:
        raise ValidationError(f"{field} cannot be smaller than {minimum}.", field)
    if number > maximum:
        raise ValidationError(f"{field} cannot be larger than {maximum}.", field)
    return number


def optional_id(value, field):
    """Empty select boxes post "" - treat that as "not set"."""
    if value in (None, "", "0"):
        return None
    return validate_int(value, field, minimum=1)


def validate_change(value):
    number = validate_int(value, "Quantity change", minimum=-100_000, maximum=100_000)
    if number == 0:
        raise ValidationError("Quantity change cannot be zero.", "change")
    return number


def validate_reason(value):
    reason = required_text(value, "Reason", max_length=40)
    if reason not in VALID_REASONS:
        allowed = ", ".join(VALID_REASONS)
        raise ValidationError(f"Reason must be one of: {allowed}.", "reason")
    return reason

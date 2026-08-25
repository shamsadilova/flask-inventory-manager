import pytest

from app import validators
from app.errors import ValidationError


def test_sku_is_upper_cased():
    assert validators.validate_sku(" kb-1001 ") == "KB-1001"


@pytest.mark.parametrize("bad", ["1234", "ABC-123", "KB1001", "", None])
def test_bad_sku_is_rejected(bad):
    with pytest.raises(ValidationError):
        validators.validate_sku(bad)


def test_price_accepts_comma_decimal():
    # Portuguese keyboards type 19,99 - the form should still work
    assert validators.validate_price("19,99") == 19.99


def test_negative_price_is_rejected():
    with pytest.raises(ValidationError) as exc:
        validators.validate_price("-1")
    assert exc.value.field == "unit_price"


def test_optional_id_treats_empty_select_as_none():
    assert validators.optional_id("", "Category") is None
    assert validators.optional_id("3", "Category") == 3


def test_change_cannot_be_zero():
    with pytest.raises(ValidationError):
        validators.validate_change("0")


def test_unknown_reason_is_rejected():
    with pytest.raises(ValidationError):
        validators.validate_reason("Because")

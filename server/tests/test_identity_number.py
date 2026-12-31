"""12: an identity number has 9 digits, padded with zeros on the left, and a correct check digit."""

import pytest

from app.domain.errors import AppError, ErrorCode, ErrorKind
from app.domain.identity_number import IdentityNumber


@pytest.mark.parametrize(
    ("typed", "stored"),
    [
        ("000000018", "000000018"),
        ("18", "000000018"),
        ("0018", "000000018"),
        (" 000000026 ", "000000026"),
    ],
)
def test_zeros_are_added_on_the_left(typed: str, stored: str) -> None:
    assert IdentityNumber.parse(typed).value == stored


@pytest.mark.parametrize(
    "typed",
    [
        "000000019",  # wrong check digit
        "0000000018",  # ten digits
        "00000-018",
        "abc",
        "",
        " ",
        "0",
        "000000000",
        "٠٠٠٠٠٠٠١٨",  # digits of another script
        "000000018\n000000018",
    ],
)
def test_anything_else_is_refused_with_a_code(typed: str) -> None:
    with pytest.raises(AppError) as error:
        IdentityNumber.parse(typed)

    assert error.value.code == ErrorCode.IDENTITY_NUMBER_INVALID
    assert error.value.kind == ErrorKind.VALIDATION
    # 10.7: the number is not repeated in the error
    assert error.value.params == {}


def test_the_same_number_typed_in_two_ways_is_equal() -> None:
    assert IdentityNumber.parse("18") == IdentityNumber.parse("000000018")


def test_it_cannot_be_built_around_the_check() -> None:
    with pytest.raises(AppError):
        IdentityNumber("000000019")


def test_the_number_is_not_shown_when_it_is_printed() -> None:
    number = IdentityNumber.parse("000000018")

    assert "18" not in repr(number)
    assert "18" not in str(number)

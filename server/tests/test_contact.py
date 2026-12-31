"""12: names, phone numbers, email addresses and user names."""

import pytest

from app.domain.contact import is_email, is_person_name, is_phone, is_username


@pytest.mark.parametrize("text", ["רחל כהן", "בן-דוד", "ז'קלין", "ד״ר לוי", "Rachel C."])
def test_a_name_is_letters_space_hyphen_dot_and_apostrophe(text: str) -> None:
    assert is_person_name(text)


@pytest.mark.parametrize("text", ["", " ", "רחל1", "a@b", "-", "א" * 51, "רחל\n"])
def test_other_names_are_refused(text: str) -> None:
    assert not is_person_name(text)


@pytest.mark.parametrize("text", ["050-0000001", "0500000001", "050 000 0001", "02-0000000"])
def test_an_israeli_phone_with_or_without_a_hyphen(text: str) -> None:
    assert is_phone(text)


@pytest.mark.parametrize("text", ["", "050-000", "150-0000001", "+972500000001", "050-00000012"])
def test_other_phones_are_refused(text: str) -> None:
    assert not is_phone(text)


@pytest.mark.parametrize("text", ["name@example.com", "a.b@mail.example.co.il"])
def test_an_email_address(text: str) -> None:
    assert is_email(text)


@pytest.mark.parametrize("text", ["", "name", "name@example", "a b@example.com", "a@b.com\n"])
def test_other_addresses_are_refused(text: str) -> None:
    assert not is_email(text)


@pytest.mark.parametrize(
    ("text", "good"),
    [("manager", True), ("a.b_c-1", True), ("ab", False), ("a" * 31, False), ("מנהל", False)],
)
def test_a_user_name_is_3_to_30_english_letters_and_digits(text: str, good: bool) -> None:
    assert is_username(text) is good

"""How names, phone numbers, email addresses and user names look (12). The approved design checks
the same formats in the form: docs/design/field-checks.js."""

import re

_HEBREW = "\u0590-\u05ff"
_PERSON_NAME = re.compile(rf"[A-Za-z{_HEBREW}][A-Za-z{_HEBREW}'\".\- ]{{0,49}}")
_PHONE = re.compile(r"0([23489]|[57][0-9])-?[0-9]{7}")
_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[A-Za-z]{2,}")
_USERNAME = re.compile(r"[A-Za-z0-9._-]{3,30}")


def is_person_name(text: str) -> bool:
    return _PERSON_NAME.fullmatch(text) is not None


def is_phone(text: str) -> bool:
    """Spaces between the digits do not matter."""
    return _PHONE.fullmatch(re.sub(r"\s", "", text)) is not None


def is_email(text: str) -> bool:
    return _EMAIL.fullmatch(text) is not None


def is_username(text: str) -> bool:
    return _USERNAME.fullmatch(text) is not None

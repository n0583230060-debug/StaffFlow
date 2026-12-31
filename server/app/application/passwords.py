"""Passwords of managers (4). Only the hash is saved."""

import secrets
from typing import Protocol

# without letters and digits that look alike: it is read from a screen and typed
_LETTERS = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
_LENGTH = 14


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...


def make_password() -> str:
    """A first password. Whoever gets it must change it at the first login."""
    return "".join(secrets.choice(_LETTERS) for _ in range(_LENGTH))

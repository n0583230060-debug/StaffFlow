"""Argon2id, with the settings the library recommends."""

import argon2


class Argon2Hasher:
    def __init__(self) -> None:
        self._argon2 = argon2.PasswordHasher()

    def hash(self, password: str) -> str:
        return self._argon2.hash(password)

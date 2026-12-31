"""Values of a user (6.1)."""

from enum import StrEnum


class Theme(StrEnum):
    LIGHT = "light"
    DARK = "dark"
    # follows the device
    SYSTEM = "system"


class LoginMethod(StrEnum):
    """Decides which permissions a login gives, also after the token is renewed (4)."""

    # name and identity number: staff permissions only
    STAFF = "staff"
    # user name and password
    ADMIN = "admin"

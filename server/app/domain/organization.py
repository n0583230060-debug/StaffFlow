"""Values of a network's own details (6.1)."""

import re
from enum import StrEnum

# one part of a web address. the database checks the same pattern
SLUG = "[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?"


def is_slug(text: str) -> bool:
    return re.fullmatch(SLUG, text) is not None


class OrganizationStatus(StrEnum):
    ACTIVE = "active"
    # no one can log in, and the data is kept
    FROZEN = "frozen"
    ENDED = "ended"


class BrandColor(StrEnum):
    """The same names as the palettes in client/src/core/theme/theme.ts."""

    PURPLE = "purple"
    BLUE = "blue"
    GREEN = "green"
    WINE = "wine"

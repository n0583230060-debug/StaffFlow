"""Values of a network's own details (6.1)."""

from enum import StrEnum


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

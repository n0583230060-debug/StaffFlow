"""Helpers shared by the tests."""

import uuid
from datetime import date, datetime, timedelta

from app.application.clock import ISRAEL
from app.domain.organization import BrandColor
from app.domain.staff import EmploymentType
from app.infrastructure.db.models import Organization, Staff

ORG_A = uuid.UUID("00000000-0000-0000-0000-00000000000a")
ORG_B = uuid.UUID("00000000-0000-0000-0000-00000000000b")
MANAGER = uuid.UUID("00000000-0000-0000-0000-0000000000b1")


def make_organization(organization_id: uuid.UUID, slug: str) -> Organization:
    return Organization(
        id=organization_id, name=f"made-up {slug}", slug=slug, brand_color=BrandColor.PURPLE
    )


def make_staff(identity_number: str = "000000018", **fields: object) -> Staff:
    """A made-up staff member, with only the fields that every one has."""
    given: dict[str, object] = {
        "employment_type": EmploymentType.TEMPORARY,
        "first_name": "made-up",
        "last_name": "person",
        "phone": "000-0000000",
    }
    return Staff(identity_number=identity_number, **{**given, **fields})


class FixedClock:
    """A Clock that stands still, so a test does not depend on the day it runs."""

    def __init__(self, moment: datetime) -> None:
        if moment.tzinfo is None:
            raise ValueError("FixedClock needs a moment with a time zone")
        self._now = moment.astimezone(ISRAEL)

    def now(self) -> datetime:
        return self._now

    def today(self) -> date:
        return self._now.date()

    def advance(self, **delta: float) -> None:
        self._now += timedelta(**delta)

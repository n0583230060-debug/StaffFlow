"""Helpers shared by the tests."""

from datetime import date, datetime, timedelta

from app.application.clock import ISRAEL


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

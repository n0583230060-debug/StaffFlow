"""The real Clock. Tests use FixedClock from tests/support.py instead."""

from datetime import date, datetime

from app.application.clock import ISRAEL


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(ISRAEL)

    def today(self) -> date:
        return self.now().date()

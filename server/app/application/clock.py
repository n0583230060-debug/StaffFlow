"""The one source of the current date and time. Code asks a Clock, never the system."""

from datetime import date, datetime
from typing import Protocol
from zoneinfo import ZoneInfo

# 9.2: the organization's zone
ISRAEL = ZoneInfo("Asia/Jerusalem")


class Clock(Protocol):
    def now(self) -> datetime:
        """The current moment, with the Israel zone attached."""
        ...

    def today(self) -> date:
        """The current date in Israel."""
        ...

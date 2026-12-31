"""9.2: dates and times are in the organization's zone, Asia/Jerusalem, and come from one Clock."""

from datetime import UTC, date, datetime

from app.application.clock import ISRAEL, Clock
from app.infrastructure.clock import SystemClock
from tests.support import FixedClock


def test_the_system_clock_answers_in_israel_time() -> None:
    now = SystemClock().now()

    assert now.tzinfo == ISRAEL
    assert abs((now.astimezone(UTC) - datetime.now(UTC)).total_seconds()) < 5


def test_today_is_the_date_in_israel_not_in_utc() -> None:
    # 23:30 UTC on 31 Dec is already 1 Jan in Israel
    clock: Clock = FixedClock(datetime(2026, 12, 31, 23, 30, tzinfo=UTC))

    assert clock.today() == date(2027, 1, 1)
    assert clock.now().tzinfo == ISRAEL


def test_a_fixed_clock_moves_only_when_told() -> None:
    clock = FixedClock(datetime(2026, 9, 1, 8, 0, tzinfo=ISRAEL))

    clock.advance(minutes=90)

    assert clock.now() == datetime(2026, 9, 1, 9, 30, tzinfo=ISRAEL)

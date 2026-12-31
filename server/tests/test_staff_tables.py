"""6.5: the rules about staff that the database itself enforces."""

from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.infrastructure.db.models import StaffEmploymentPeriod, User
from app.infrastructure.db.session import flush
from tests.conftest import OpenSession
from tests.support import ORG_B, FixedClock, make_staff


def test_an_identity_number_is_unique_also_against_inactive_staff(db: Session) -> None:
    former = make_staff("000000018")
    db.add(former)
    flush(db)
    # she stopped working, so she is inactive but not deleted
    db.add(
        StaffEmploymentPeriod(
            staff_id=former.id, start_date=date(2020, 9, 1), end_date=date(2021, 6, 30)
        )
    )
    flush(db)

    db.add(make_staff("000000018"))
    with pytest.raises(IntegrityError, match="uq_staff_organization_id_identity_number"):
        flush(db)


def test_a_number_that_was_added_by_mistake_and_deleted_can_be_added_again(
    db: Session, clock: FixedClock
) -> None:
    mistake = make_staff("000000018")
    db.add(mistake)
    flush(db)
    mistake.deleted_at = clock.now()
    flush(db)

    db.add(make_staff("000000018"))
    flush(db)


def test_a_database_error_does_not_show_the_values_that_were_sent(db: Session) -> None:
    # 10.7: a command prints the message of an error that it did not expect
    db.add(make_staff("000000018", phone="050-0000001"))
    flush(db)
    db.add(make_staff("000000018", phone="050-0000001"))
    with pytest.raises(IntegrityError) as error:
        flush(db)

    assert "050-0000001" not in str(error.value)


def test_the_same_number_can_work_in_two_networks(db: Session, open_session: OpenSession) -> None:
    db.add(make_staff("000000018"))
    flush(db)
    db.commit()

    with open_session(ORG_B) as session:
        session.add(make_staff("000000018"))
        flush(session)


def test_an_identity_number_that_is_not_nine_digits_is_refused(db: Session) -> None:
    db.add(make_staff("18"))
    with pytest.raises(IntegrityError, match="ck_staff_identity_number_format"):
        flush(db)


@pytest.mark.parametrize(
    ("start", "end", "rule"),
    [
        # the last day of the first period is still a work day
        (date(2026, 6, 30), None, "ex_staff_employment_period_overlap"),
        (date(2026, 1, 1), date(2026, 2, 1), "ex_staff_employment_period_overlap"),
        (date(2027, 2, 1), date(2027, 1, 1), "ck_staff_employment_period_dates_in_order"),
    ],
)
def test_wrong_employment_periods_are_refused(
    db: Session, start: date, end: date | None, rule: str
) -> None:
    staff = make_staff()
    db.add(staff)
    flush(db)
    db.add(
        StaffEmploymentPeriod(
            staff_id=staff.id, start_date=date(2025, 9, 1), end_date=date(2026, 6, 30)
        )
    )
    flush(db)

    db.add(StaffEmploymentPeriod(staff_id=staff.id, start_date=start, end_date=end))
    with pytest.raises(IntegrityError, match=rule):
        flush(db)


def test_she_can_come_back_the_day_after(db: Session) -> None:
    staff = make_staff()
    db.add(staff)
    flush(db)
    first = StaffEmploymentPeriod(
        staff_id=staff.id, start_date=date(2025, 9, 1), end_date=date(2026, 6, 30)
    )
    db.add_all([first, StaffEmploymentPeriod(staff_id=staff.id, start_date=date(2026, 7, 1))])
    flush(db)


def test_a_user_name_is_unique_in_any_case_of_letters(db: Session) -> None:
    db.add(User(username="Manager"))
    flush(db)
    db.add(User(username="manager"))
    with pytest.raises(IntegrityError, match="uq_user_organization_id_username"):
        flush(db)

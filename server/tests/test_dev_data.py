"""1a-05: made-up data for development. It adds only what is missing, and never in production."""

from datetime import date

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.cli import create_organization, dev_data
from app.domain.permission import RoleName
from app.infrastructure.db.models import (
    Organization,
    Role,
    Staff,
    StaffEmploymentPeriod,
    User,
    UserRole,
)
from app.infrastructure.settings import Environment
from tests.conftest import OpenSession
from tests.test_create_organization import arguments

type Factory = sessionmaker[Session]
DEVELOPMENT = Environment.DEVELOPMENT


@pytest.fixture
def network(session_factory: Factory, capsys: pytest.CaptureFixture[str]) -> None:
    assert create_organization.run(arguments(), session_factory) == 0
    capsys.readouterr()


def open_network(session_factory: Factory, open_session: OpenSession, slug: str) -> Session:
    with session_factory() as session:
        found = session.scalars(select(Organization.id).where(Organization.slug == slug)).one()
    return open_session(found)


def count(session: Session, model: type) -> int:
    return session.scalar(select(func.count()).select_from(model)) or 0


def test_the_two_staff_members_of_the_design_are_added(
    network: None, session_factory: Factory, open_session: OpenSession
) -> None:
    assert dev_data.run([], session_factory, DEVELOPMENT) == 0

    db = open_network(session_factory, open_session, "made-up")
    staff = db.scalars(select(Staff).order_by(Staff.identity_number)).all()
    assert [(s.first_name, s.last_name, s.identity_number) for s in staff] == [
        ("רחל", "כהן", "000000018"),
        ("מרים", "אדלר", "000000067"),
    ]
    # 12: what a permanent staff member must have. the position comes in 1b-02
    for s in staff:
        assert s.employment_type == "permanent"
        assert s.address and s.birth_date and s.phone
    starts = dict(
        db.execute(select(StaffEmploymentPeriod.staff_id, StaffEmploymentPeriod.start_date)).all()
    )
    assert starts[staff[0].id] == date(2024, 9, 1)
    assert len(starts) == 2


def test_each_of_them_has_a_user_with_staff_permissions_only(
    network: None, session_factory: Factory, open_session: OpenSession
) -> None:
    dev_data.run([], session_factory, DEVELOPMENT)

    db = open_network(session_factory, open_session, "made-up")
    users = db.scalars(select(User).where(User.staff_id.is_not(None))).all()
    assert len(users) == 2
    for user in users:
        assert (user.username, user.password_hash) == (None, None)
        query = select(Role.name).join(UserRole, UserRole.role_id == Role.id)
        assert list(db.scalars(query.where(UserRole.user_id == user.id))) == [RoleName.STAFF]


def test_a_second_run_adds_nothing(
    network: None,
    session_factory: Factory,
    open_session: OpenSession,
    capsys: pytest.CaptureFixture[str],
) -> None:
    dev_data.run([], session_factory, DEVELOPMENT)
    first = capsys.readouterr().out
    assert dev_data.run([], session_factory, DEVELOPMENT) == 0
    second = capsys.readouterr().out

    assert "Added: 8" in first
    assert "Added: 0" in second
    db = open_network(session_factory, open_session, "made-up")
    assert [count(db, m) for m in (Staff, StaffEmploymentPeriod, User)] == [2, 2, 3]


def test_a_second_run_completes_what_is_missing_and_keeps_what_was_changed(
    network: None, session_factory: Factory, open_session: OpenSession
) -> None:
    dev_data.run([], session_factory, DEVELOPMENT)
    db = open_network(session_factory, open_session, "made-up")
    rachel, miriam = db.scalars(select(Staff).order_by(Staff.identity_number)).all()
    rachel.phone = "050-0000009"
    period = db.scalars(
        select(StaffEmploymentPeriod).where(StaffEmploymentPeriod.staff_id == miriam.id)
    ).one()
    period.deleted_at = period.created_at
    db.commit()

    dev_data.run([], session_factory, DEVELOPMENT)

    db.expire_all()
    assert rachel.phone == "050-0000009"
    again = select(StaffEmploymentPeriod.id).where(
        StaffEmploymentPeriod.staff_id == miriam.id, StaffEmploymentPeriod.deleted_at.is_(None)
    )
    assert db.scalars(again).one() != period.id


@pytest.mark.parametrize("environment", [Environment.PRODUCTION, Environment.TESTING])
def test_it_refuses_to_run_outside_development(
    network: None,
    session_factory: Factory,
    open_session: OpenSession,
    capsys: pytest.CaptureFixture[str],
    environment: Environment,
) -> None:
    assert dev_data.run([], session_factory, environment) == 1

    assert "only in development" in capsys.readouterr().err
    assert count(open_network(session_factory, open_session, "made-up"), Staff) == 0


def test_without_a_network_it_says_what_to_run_first(
    session_factory: Factory, capsys: pytest.CaptureFixture[str]
) -> None:
    assert dev_data.run([], session_factory, DEVELOPMENT) == 1

    assert "create_organization" in capsys.readouterr().err


def test_with_two_networks_it_asks_which_one(
    network: None,
    session_factory: Factory,
    open_session: OpenSession,
    capsys: pytest.CaptureFixture[str],
) -> None:
    create_organization.run(arguments(site="other"), session_factory)

    assert dev_data.run([], session_factory, DEVELOPMENT) == 1
    assert "--site" in capsys.readouterr().err

    assert dev_data.run(["--site", "other"], session_factory, DEVELOPMENT) == 0
    assert count(open_network(session_factory, open_session, "made-up"), Staff) == 0
    assert count(open_network(session_factory, open_session, "other"), Staff) == 2


def test_a_wrong_address_is_refused_also_when_there_is_one_network(
    network: None, session_factory: Factory, capsys: pytest.CaptureFixture[str]
) -> None:
    assert dev_data.run(["--site", "mistake"], session_factory, DEVELOPMENT) == 1

    assert "mistake" in capsys.readouterr().err

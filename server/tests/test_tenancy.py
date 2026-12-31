"""10.8: rows of one network are never shown to another, with or without a filter in the query."""

import uuid
from pathlib import Path

import pytest
from sqlalchemy import Connection, Engine, insert, select, text, update
from sqlalchemy.exc import IntegrityError, ProgrammingError
from sqlalchemy.orm import Session, aliased

from app.infrastructure.db.models import Organization, Role, Staff, User
from app.infrastructure.db.session import flush, make_session_factory, set_organization
from app.infrastructure.settings import get_settings
from tests.conftest import OpenSession
from tests.support import ORG_A, ORG_B, FixedClock, make_organization, make_staff


@pytest.fixture
def staff_of_b(open_session: OpenSession, two_organizations: None) -> uuid.UUID:
    with open_session(ORG_B) as session:
        staff = make_staff(first_name="only-in-b")
        session.add(staff)
        flush(session)
        session.commit()
        return staff.id


def test_the_server_user_does_not_own_tables_and_does_not_bypass_rls(
    connection: Connection,
) -> None:
    user = connection.execute(
        text("SELECT current_user, rolsuper, rolbypassrls FROM pg_roles WHERE rolname=current_user")
    ).one()
    owned = connection.scalar(text("SELECT count(*) FROM pg_tables WHERE tableowner=current_user"))

    assert tuple(user) == (get_settings().app_db_user, False, False)
    assert owned == 0


def test_a_query_without_a_filter_returns_only_this_network(
    staff_of_b: uuid.UUID, db: Session
) -> None:
    db.add(make_staff("000000026", first_name="only-in-a"))
    flush(db)

    assert [s.first_name for s in db.scalars(select(Staff))] == ["only-in-a"]
    assert [s.first_name for s in db.scalars(select(aliased(Staff)))] == ["only-in-a"]
    assert db.get(Staff, staff_of_b) is None


def test_the_filter_is_also_in_the_query_itself(owner_engine: Engine, clock: FixedClock) -> None:
    """Row-level security is off for the table owner, so here only the SQLAlchemy filter works."""
    with owner_engine.connect() as conn:
        factory = make_session_factory(conn, clock, join_transaction_mode="create_savepoint")
        transaction = conn.begin()
        for organization_id, name in ((ORG_A, "network-a"), (ORG_B, "network-b")):
            with factory() as session:
                set_organization(session, organization_id)
                session.add(make_organization(organization_id, name))
                flush(session)
                session.add(Role(name=name))
                flush(session)
                session.commit()
        with factory() as session:
            assert session.scalar(text("SELECT count(*) FROM role")) == 2
            assert session.scalars(select(Role.name)).all() == []
        with factory() as session:
            set_organization(session, ORG_A)
            assert session.scalar(text("SELECT count(*) FROM role")) == 2
            assert session.scalars(select(Role.name)).all() == ["network-a"]
        transaction.rollback()


def test_direct_sql_returns_only_this_network(staff_of_b: uuid.UUID, db: Session) -> None:
    assert db.scalar(text("SELECT count(*) FROM staff")) == 0
    changed = db.connection().execute(text("UPDATE staff SET first_name = 'taken over'"))

    assert changed.rowcount == 0


def test_a_session_without_a_network_sees_nothing(
    staff_of_b: uuid.UUID, open_session: OpenSession
) -> None:
    with open_session(None) as session:
        assert session.scalar(text("SELECT count(*) FROM staff")) == 0
        assert session.scalars(select(Staff)).all() == []


def test_a_row_cannot_be_written_into_another_network(db: Session) -> None:
    db.add(make_staff(organization_id=ORG_B))

    with pytest.raises(ProgrammingError, match="row-level security"):
        flush(db)


def test_a_row_cannot_be_moved_to_another_network(db: Session) -> None:
    staff = make_staff()
    db.add(staff)
    flush(db)
    staff.organization_id = ORG_B

    with pytest.raises(ProgrammingError, match="row-level security"):
        flush(db)


def test_a_link_to_a_row_of_another_network_is_refused(staff_of_b: uuid.UUID, db: Session) -> None:
    db.add(User(staff_id=staff_of_b))

    with pytest.raises(IntegrityError, match="fk_user_staff_id_staff"):
        flush(db)


def test_a_network_sees_and_changes_only_its_own_details(db: Session) -> None:
    assert db.scalars(select(Organization.id)).all() == [ORG_A]
    changed = db.connection().execute(text("UPDATE organization SET name = 'taken over'"))

    assert changed.rowcount == 1


def test_the_network_of_a_session_is_set_once(db: Session) -> None:
    with pytest.raises(RuntimeError):
        set_organization(db, ORG_B)


def test_the_network_is_not_set_inside_a_savepoint(open_session: OpenSession) -> None:
    with (
        open_session(None) as session,
        session.begin_nested(),
        pytest.raises(RuntimeError, match="begin_nested"),
    ):
        set_organization(session, ORG_A)


def test_the_setting_does_not_stay_on_the_connection(
    connection: Connection, open_session: OpenSession, staff_of_b: uuid.UUID
) -> None:
    with open_session(ORG_B) as session:
        assert session.scalar(text("SELECT count(*) FROM staff")) == 1
        session.commit()

    with open_session(None) as session:
        assert session.scalar(text("SELECT count(*) FROM staff")) == 0


def test_the_server_cannot_delete_rows_or_change_the_permissions(db: Session) -> None:
    for statement in ("DELETE FROM staff", "UPDATE permission SET code = 'x'"):
        with pytest.raises(ProgrammingError, match="permission denied"), db.begin_nested():
            db.connection().execute(text(statement))


def test_no_code_uses_the_bulk_functions_that_skip_the_audit_log() -> None:
    app = Path(__file__).resolve().parents[1] / "app"
    found = [f.name for f in app.rglob("*.py") if ".bulk_" in f.read_text(encoding="utf-8")]

    assert found == []


def test_a_statement_that_skips_the_audit_log_is_refused(db: Session) -> None:
    staff = make_staff()
    db.add(staff)
    flush(db)

    with pytest.raises(RuntimeError):
        db.execute(update(Staff).values(first_name="x"))
    with pytest.raises(RuntimeError):
        db.execute(insert(Role), [{"name": "x"}])
    db.delete(staff)
    with pytest.raises(RuntimeError):
        flush(db)

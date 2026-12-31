"""6: every table has the shared fields, filled on save, and Version stops a stale overwrite."""

from datetime import datetime

import pytest
from sqlalchemy import func, inspect, select, text
from sqlalchemy.orm import Session

from app.application.clock import ISRAEL
from app.domain.errors import AppError, ErrorCode
from app.infrastructure.db.models import Role
from app.infrastructure.db.session import check_version, flush, set_actor
from tests.conftest import OpenSession
from tests.support import MANAGER, ORG_A, FixedClock


def test_the_table_has_every_shared_field_in_snake_case(db: Session) -> None:
    columns = {c["name"] for c in inspect(db.connection()).get_columns("role")}

    assert columns == {
        "id",
        "organization_id",
        "created_at",
        "created_by",
        "updated_at",
        "updated_by",
        "deleted_at",
        "version",
        "name",
    }


def test_constraint_names_follow_one_rule(db: Session) -> None:
    assert inspect(db.connection()).get_pk_constraint("role")["name"] == "pk_role"


def test_saving_fills_who_when_and_which_network(db: Session, clock: FixedClock) -> None:
    set_actor(db, MANAGER)
    role = Role(name="made-up role")
    db.add(role)
    flush(db)

    assert role.organization_id == ORG_A
    assert role.created_at == role.updated_at == datetime(2026, 9, 1, 8, 0, tzinfo=ISRAEL)
    assert role.created_by == role.updated_by == MANAGER
    assert role.deleted_at is None
    assert role.version == 1

    clock.advance(hours=2)
    set_actor(db, None)
    role.name = "renamed role"
    flush(db)

    assert role.updated_at == datetime(2026, 9, 1, 10, 0, tzinfo=ISRAEL)
    assert role.created_by == MANAGER
    assert role.updated_by is None
    assert role.version == 2


def test_saving_over_a_newer_version_fails_with_a_conflict_code(db: Session) -> None:
    role = Role(name="made-up role")
    db.add(role)
    flush(db)
    # someone else saves the same row first
    db.execute(
        text("UPDATE role SET version = version + 1, name = 'theirs' WHERE id = :id"),
        {"id": role.id},
    )

    role.name = "my change"
    with pytest.raises(AppError) as error:
        flush(db)

    assert error.value.code == ErrorCode.CONCURRENCY_CONFLICT


def test_a_screen_that_was_opened_before_another_save_cannot_overwrite_it(
    open_session: OpenSession, db: Session
) -> None:
    role = Role(name="made-up role")
    db.add(role)
    flush(db)
    role_id, opened_with = role.id, role.version
    role.name = "saved by someone else"
    flush(db)
    db.commit()

    # a later request: the row is read again, so only the version of the screen is old
    with open_session(ORG_A) as later:
        found = later.get_one(Role, role_id)
        with pytest.raises(AppError) as error:
            check_version(found, opened_with)
        check_version(found, 2)

        assert error.value.code == ErrorCode.CONCURRENCY_CONFLICT
        assert found.name == "saved by someone else"


# 10.3: each test runs in a transaction that is rolled back. the two tests below run in this order
def test_isolation_first_a_test_writes_and_commits(db: Session) -> None:
    db.add(Role(name="left behind?"))
    flush(db)
    db.commit()


def test_isolation_then_the_next_test_sees_nothing_of_it(db: Session) -> None:
    assert db.scalar(select(func.count()).select_from(Role)) == 0

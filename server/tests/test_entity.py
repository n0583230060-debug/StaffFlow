"""6: every table has the shared fields, filled on save, and Version stops a stale overwrite."""

import uuid
from datetime import datetime

import pytest
from sqlalchemy import Connection, inspect, text
from sqlalchemy.orm import Mapped, Session

from app.application.clock import ISRAEL
from app.domain.errors import AppError, ErrorCode
from app.infrastructure.db.base import Entity
from app.infrastructure.db.session import flush, set_actor
from tests.support import FixedClock

ORG = uuid.UUID("00000000-0000-0000-0000-00000000000a")
MANAGER = uuid.UUID("00000000-0000-0000-0000-0000000000b1")


class SampleGarden(Entity):
    """A table that lives only inside the test's transaction."""

    __tablename__ = "sample_garden"
    garden_name: Mapped[str]


@pytest.fixture
def sample_table(connection: Connection) -> None:
    SampleGarden.__table__.create(connection)


def test_the_table_has_every_shared_field_in_snake_case(sample_table: None, db: Session) -> None:
    columns = {c["name"] for c in inspect(db.connection()).get_columns("sample_garden")}

    assert columns == {
        "id",
        "organization_id",
        "created_at",
        "created_by",
        "updated_at",
        "updated_by",
        "deleted_at",
        "version",
        "garden_name",
    }


def test_constraint_names_follow_one_rule(sample_table: None, db: Session) -> None:
    assert inspect(db.connection()).get_pk_constraint("sample_garden")["name"] == "pk_sample_garden"


def test_saving_fills_who_and_when_from_the_clock(
    sample_table: None, db: Session, clock: FixedClock
) -> None:
    set_actor(db, MANAGER)
    garden = SampleGarden(organization_id=ORG, garden_name="made-up garden")
    db.add(garden)
    flush(db)

    assert garden.created_at == garden.updated_at == datetime(2026, 9, 1, 8, 0, tzinfo=ISRAEL)
    assert garden.created_by == garden.updated_by == MANAGER
    assert garden.deleted_at is None
    assert garden.version == 1

    clock.advance(hours=2)
    set_actor(db, None)
    garden.garden_name = "renamed garden"
    flush(db)

    assert garden.updated_at == datetime(2026, 9, 1, 10, 0, tzinfo=ISRAEL)
    assert garden.created_by == MANAGER
    assert garden.updated_by is None
    assert garden.version == 2


def test_saving_over_a_newer_version_fails_with_a_conflict_code(
    sample_table: None, db: Session
) -> None:
    garden = SampleGarden(organization_id=ORG, garden_name="made-up garden")
    db.add(garden)
    flush(db)
    # someone else saves the same row first
    db.execute(
        text("UPDATE sample_garden SET version = version + 1 WHERE id = :id"), {"id": garden.id}
    )

    garden.garden_name = "my change"
    with pytest.raises(AppError) as error:
        flush(db)

    assert error.value.code == ErrorCode.CONCURRENCY_CONFLICT


# 10.3: each test runs in a transaction that is rolled back. the two tests below run in this order
def test_isolation_first_a_test_writes_and_commits(sample_table: None, db: Session) -> None:
    db.add(SampleGarden(organization_id=ORG, garden_name="left behind?"))
    flush(db)
    db.commit()


def test_isolation_then_the_next_test_sees_nothing_of_it(connection: Connection) -> None:
    assert not inspect(connection).has_table("sample_garden")

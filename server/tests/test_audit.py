"""6.4: every save writes one row to the audit log, with personal numbers hidden."""

import uuid
from datetime import date, datetime

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.orm import Session

from app.application.clock import ISRAEL
from app.domain.audit import AuditAction
from app.domain.errors import AppError
from app.domain.user import LoginMethod
from app.infrastructure.db.base import AUDIT, AUDIT_HIDDEN, Base
from app.infrastructure.db.models import (
    AuditLog,
    Organization,
    PasswordResetToken,
    RefreshToken,
    Role,
    StaffEmploymentPeriod,
    User,
    UserRole,
)
from app.infrastructure.db.session import flush, set_actor
from tests.conftest import OpenSession
from tests.support import MANAGER, ORG_A, FixedClock, make_staff


def rows(db: Session, entity_id: uuid.UUID) -> list[AuditLog]:
    query = select(AuditLog).where(AuditLog.entity_id == entity_id).order_by(AuditLog.id)
    return list(db.scalars(query))


def test_creating_updating_and_deleting_each_write_one_row(db: Session, clock: FixedClock) -> None:
    set_actor(db, MANAGER)
    staff = make_staff(first_name="before", birth_date=date(1990, 5, 1))
    db.add(staff)
    flush(db)
    clock.advance(hours=1)
    staff.first_name = "after"
    staff.birth_date = None
    flush(db)
    staff.deleted_at = clock.now()
    flush(db)

    created, updated, deleted = rows(db, staff.id)
    assert (created.action, created.entity_name) == (AuditAction.CREATE, "staff")
    assert created.old_values is None
    # empty fields and the technical ones are left out
    assert created.new_values == {
        "employment_type": "temporary",
        "first_name": "before",
        "last_name": "person",
        "identity_number": "***",
        "phone": "000-0000000",
        "birth_date": "1990-05-01",
    }
    assert created.user_id == MANAGER
    assert created.timestamp == datetime(2026, 9, 1, 8, 0, tzinfo=ISRAEL)
    assert created.organization_id == ORG_A

    assert updated.action == AuditAction.UPDATE
    assert updated.old_values == {"first_name": "before", "birth_date": "1990-05-01"}
    assert updated.new_values == {"first_name": "after", "birth_date": None}
    assert updated.timestamp == datetime(2026, 9, 1, 9, 0, tzinfo=ISRAEL)

    assert deleted.action == AuditAction.DELETE
    assert deleted.old_values is not None
    assert deleted.old_values["first_name"] == "after"
    assert deleted.new_values is None


def test_undoing_a_delete_writes_one_row(db: Session, clock: FixedClock) -> None:
    role = Role(name="made-up role", deleted_at=clock.now())
    db.add(role)
    flush(db)
    role.deleted_at = None
    flush(db)

    last = rows(db, role.id)[-1]
    assert (last.action, last.old_values, last.new_values) == (
        AuditAction.RESTORE,
        None,
        {"name": "made-up role"},
    )


def test_a_field_that_changes_together_with_a_delete_or_a_restore_is_kept(
    db: Session, clock: FixedClock
) -> None:
    role = Role(name="first")
    db.add(role)
    flush(db)
    role.name, role.deleted_at = "second", clock.now()
    flush(db)
    role.name, role.deleted_at = "third", None
    flush(db)

    _, deleted, restored = rows(db, role.id)
    assert (deleted.action, deleted.old_values, deleted.new_values) == (
        AuditAction.DELETE,
        {"name": "first"},
        {"name": "second"},
    )
    assert (restored.action, restored.old_values, restored.new_values) == (
        AuditAction.RESTORE,
        {"name": "second"},
        {"name": "third"},
    )


def test_the_old_value_is_known_also_when_the_row_was_not_read_first(db: Session) -> None:
    role = Role(name="before")
    db.add(role)
    flush(db)
    # after a commit nothing is loaded, and the new value is set without reading the old one
    db.commit()
    role.name = "after"
    flush(db)

    last = rows(db, role.id)[-1]
    assert (last.old_values, last.new_values) == ({"name": "before"}, {"name": "after"})


def test_a_save_that_changes_nothing_writes_nothing(db: Session) -> None:
    role = Role(name="same")
    db.add(role)
    flush(db)
    role.name = "same"
    flush(db)

    assert len(rows(db, role.id)) == 1


def test_a_save_that_failed_writes_nothing(db: Session) -> None:
    role = Role(name="before")
    db.add(role)
    flush(db)
    db.commit()
    role_id = role.id
    # someone else saves the same row after it was read
    db.connection().execute(text("UPDATE role SET version = 7"))
    role.name = "after"
    with pytest.raises(AppError):
        flush(db)

    assert [r.action for r in rows(db, role_id)] == [AuditAction.CREATE]


def test_changing_an_identity_number_is_logged_without_the_number(db: Session) -> None:
    staff = make_staff("000000018")
    db.add(staff)
    flush(db)
    staff.identity_number = "000000026"
    flush(db)

    last = rows(db, staff.id)[-1]
    assert last.old_values == last.new_values == {"identity_number": "***"}
    every_row = db.scalar(text("SELECT string_agg(audit_log::text, '') FROM audit_log"))
    assert "000000018" not in every_row
    assert "000000026" not in every_row


def test_technical_login_changes_are_not_logged(db: Session, clock: FixedClock) -> None:
    user = User(username="made-up")
    db.add(user)
    flush(db)
    user.failed_attempts = 3
    user.last_login_at = user.locked_until = clock.now()
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash="made-up",
            login_method=LoginMethod.ADMIN,
            expires_at=clock.now(),
        )
    )
    db.add(PasswordResetToken(user_id=user.id, token_hash="made-up", expires_at=clock.now()))
    flush(db)

    assert len(rows(db, user.id)) == 1
    assert set(db.scalars(select(AuditLog.entity_name))) == {"organization", "user"}


def test_a_new_password_turning_off_a_user_and_new_permissions_are_logged(db: Session) -> None:
    user = User(username="made-up", password_hash="first-hash")
    role = Role(name="made-up role")
    db.add_all([user, role])
    flush(db)
    # the counter changes in the same save, and still does not show
    user.password_hash, user.failed_attempts = "second-hash", 0
    user.must_change_password = True
    flush(db)
    user.is_active = False
    flush(db)
    link = UserRole(user_id=user.id, role_id=role.id)
    db.add(link)
    flush(db)

    _, password, turned_off = rows(db, user.id)
    assert password.old_values == {"password_hash": "***", "must_change_password": False}
    assert password.new_values == {"password_hash": "***", "must_change_password": True}
    assert turned_off.new_values == {"is_active": False}
    assert rows(db, link.id)[0].new_values == {"user_id": str(user.id), "role_id": str(role.id)}
    every_row = db.scalar(text("SELECT string_agg(audit_log::text, '') FROM audit_log"))
    assert "-hash" not in every_row


def test_changing_the_network_details_is_logged_under_that_network(db: Session) -> None:
    network = db.get_one(Organization, ORG_A)
    network.name = "new name"
    flush(db)

    last = rows(db, ORG_A)[-1]
    assert (last.organization_id, last.new_values) == (ORG_A, {"name": "new name"})


def test_several_records_in_one_save_have_one_row_each(db: Session) -> None:
    staff = make_staff()
    db.add(staff)
    flush(db)
    period = StaffEmploymentPeriod(staff_id=staff.id, start_date=date(2026, 9, 1))
    staff.phone = "000-1111111"
    db.add(period)
    flush(db)

    assert len(rows(db, period.id)) == 1
    assert len(rows(db, staff.id)) == 2


def test_a_row_of_the_log_cannot_be_changed_or_deleted(
    db: Session, open_session: OpenSession
) -> None:
    for statement in ("UPDATE audit_log SET user_id = NULL", "DELETE FROM audit_log"):
        with pytest.raises(ProgrammingError, match="permission denied"), db.begin_nested():
            db.connection().execute(text(statement))


def test_every_secret_column_is_hidden() -> None:
    secret = ("identity_number", "account_number", "password_hash", "token_hash")
    found = [c for t in Base.metadata.tables.values() for c in t.columns if c.name in secret]

    assert len(found) >= 4
    assert [str(c) for c in found if c.info.get(AUDIT) != AUDIT_HIDDEN[AUDIT]] == []

"""4: the permissions are written in one place, and the database and the client get them from it."""

import pytest
from sqlalchemy import Engine, text

from app.api.main import create_app
from app.domain.permission import DESCRIPTIONS, ROLE_PERMISSIONS, Permission, RoleName
from app.infrastructure.clock import SystemClock
from app.infrastructure.db.permission_table import sync_permissions

# the table in chapter 4, row by row
MANAGER = {
    "gardens.view",
    "staff.view",
    "gardens.edit",
    "staff.edit",
    "schedule.edit",
    "schedule.view",
    "absence.documents",
    "documents.delete",
    "requests.approve",
    "reports.view",
    "settings.manage",
    "users.manage",
    "months.lock",
}
STAFF = {"schedule.view.own", "absence.documents.own", "requests.create", "reports.view.own"}


@pytest.mark.parametrize(
    ("role", "codes"),
    [
        (RoleName.ADMIN, MANAGER),
        (RoleName.STAFF, STAFF),
        # only for a manager that was marked
        (RoleName.STAFF_PRIVATE, {"staff.private"}),
    ],
)
def test_each_role_has_the_permissions_of_the_table(role: RoleName, codes: set[str]) -> None:
    assert {p.value for p in ROLE_PERMISSIONS[role]} == codes


def test_every_permission_belongs_to_a_role() -> None:
    assert set(Permission) == set().union(*ROLE_PERMISSIONS.values())


def test_the_migrations_fill_the_permission_table_from_the_code(owner_engine: Engine) -> None:
    with owner_engine.connect() as conn:
        rows = conn.execute(text("SELECT code, description FROM permission")).all()

    assert {r.code: r.description for r in rows} == {p.value: DESCRIPTIONS[p] for p in Permission}


def test_filling_the_table_again_changes_only_what_is_different(owner_engine: Engine) -> None:
    every_row = text("SELECT id, code, description, version FROM permission ORDER BY code")
    with owner_engine.connect() as conn:
        before = conn.execute(every_row).all()
        sync_permissions(conn, SystemClock())
        assert conn.execute(every_row).all() == before

        conn.execute(text("UPDATE permission SET description = 'old' WHERE code = 'schedule.edit'"))
        sync_permissions(conn, SystemClock())
        after = conn.execute(every_row).all()
        conn.rollback()

    assert [(r.id, r.description) for r in after] == [(r.id, r.description) for r in before]


def test_the_client_gets_the_permissions_from_openapi() -> None:
    schema = create_app().openapi()["components"]["schemas"]["Permission"]

    assert set(schema["enum"]) == {p.value for p in Permission}

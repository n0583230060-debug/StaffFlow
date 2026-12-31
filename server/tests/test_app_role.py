"""10.8: the server's database user is made in every database, also one that already exists."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Connection, Engine, text

from app.infrastructure.db.app_role import ensure_app_role

NAME = "gan_role_for_test"


@pytest.fixture
def owner(owner_engine: Engine) -> Iterator[Connection]:
    with owner_engine.connect() as conn:
        yield conn
        conn.rollback()


def stored_password(conn: Connection) -> str | None:
    return conn.scalar(text("SELECT rolpassword FROM pg_authid WHERE rolname = :n"), {"n": NAME})


def test_it_is_created_once_and_its_password_follows_the_settings(owner: Connection) -> None:
    ensure_app_role(owner, NAME, "first made-up")
    first = stored_password(owner)
    ensure_app_role(owner, NAME, "second 'made-up'")
    second = stored_password(owner)

    assert first is not None and second is not None
    assert first != second
    assert first.startswith("SCRAM-SHA-256$")
    flags = owner.execute(
        text(
            "SELECT rolcanlogin, rolsuper, rolbypassrls, rolcreatedb, rolcreaterole"
            " FROM pg_roles WHERE rolname = :n"
        ),
        {"n": NAME},
    ).one()
    assert tuple(flags) == (True, False, False, False, False)


@pytest.mark.parametrize("power", ["SUPERUSER", "BYPASSRLS"])
def test_a_user_that_goes_around_row_level_security_is_refused(
    owner: Connection, power: str
) -> None:
    owner.execute(text(f"CREATE ROLE {NAME} {power}"))

    with pytest.raises(RuntimeError):
        ensure_app_role(owner, NAME, "made-up")


def test_the_table_owner_is_refused(owner: Connection) -> None:
    table_owner = owner.scalar(text("SELECT current_user"))
    assert table_owner is not None

    with pytest.raises(RuntimeError):
        ensure_app_role(owner, table_owner, "made-up")


def test_a_member_of_the_table_owner_is_refused(owner: Connection) -> None:
    table_owner = owner.scalar(text("SELECT quote_ident(current_user)"))
    owner.execute(text(f"CREATE ROLE {NAME}"))
    owner.execute(text(f"GRANT {table_owner} TO {NAME}"))

    with pytest.raises(RuntimeError):
        ensure_app_role(owner, NAME, "made-up")

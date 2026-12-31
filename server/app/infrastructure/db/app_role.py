"""The database user of the running server (10.8). Made before the migrations, on every run, so a
database that already exists gets it too."""

from psycopg import Connection as PsycopgConnection
from psycopg import sql
from sqlalchemy import Connection, text


def ensure_app_role(connection: Connection, name: str, password: str) -> None:
    """Creates the user if it is missing, and sets its password to the one in the settings.

    Fails when the user could go around row-level security: a superuser, a user that bypasses it,
    or the table owner itself.
    """
    driver = connection.connection.driver_connection
    assert isinstance(driver, PsycopgConnection)
    role = sql.Identifier(name)
    find = text("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname = :name")

    if connection.execute(find, {"name": name}).one_or_none() is None:
        driver.execute(sql.SQL("CREATE ROLE {}").format(role))
    if connection.scalar(find, {"name": name}) or connection.scalar(
        text("SELECT pg_has_role(:name, current_user, 'MEMBER')"), {"name": name}
    ):
        raise RuntimeError("APP_DB_USER must not own the tables or bypass row-level security")

    # only the hash is sent, so the password cannot show up in the database log
    hashed = driver.pgconn.encrypt_password(password.encode(), name.encode(), b"scram-sha-256")
    driver.execute(
        sql.SQL("ALTER ROLE {} WITH LOGIN PASSWORD {}").format(role, sql.Literal(hashed.decode()))
    )

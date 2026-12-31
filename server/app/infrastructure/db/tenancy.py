"""Row-level security (10.8): the database itself shows and accepts only rows of one network.

session.py tells the database which network, at the start of every transaction. When it was not
told, no row is visible. A migration that makes a table calls one of the functions below.
"""

from sqlalchemy import Connection, text

# the transaction setting that holds the network
SETTING = "app.organization_id"
# a setting that was never set is null, and one from an earlier transaction is an empty string
_CURRENT = f"NULLIF(current_setting('{SETTING}', true), '')::uuid"

USE_ORGANIZATION = text(f"SELECT set_config('{SETTING}', :organization_id, true)")


def _protect(connection: Connection, table: str, app_role: str, grants: str) -> None:
    quote = connection.dialect.identifier_preparer.quote
    connection.execute(text(f"ALTER TABLE {quote(table)} ENABLE ROW LEVEL SECURITY"))
    # no DELETE for any table: deleting is a soft delete
    connection.execute(text(f"GRANT {grants} ON {quote(table)} TO {quote(app_role)}"))


def _policy(connection: Connection, table: str, name: str, rule: str) -> None:
    quote = connection.dialect.identifier_preparer.quote
    connection.execute(text(f"CREATE POLICY {name} ON {quote(table)} {rule}"))


def _only(column: str) -> str:
    return f"USING ({column} = {_CURRENT}) WITH CHECK ({column} = {_CURRENT})"


def protect_table(connection: Connection, table: str, app_role: str) -> None:
    """For every table with organization_id."""
    _protect(connection, table, app_role, "SELECT, INSERT, UPDATE")
    _policy(connection, table, "tenant", _only("organization_id"))


def protect_audit_table(connection: Connection, table: str, app_role: str) -> None:
    """Like protect_table, but a row can only be added and read."""
    _protect(connection, table, app_role, "SELECT, INSERT")
    _policy(connection, table, "tenant", _only("organization_id"))


def protect_organization_table(connection: Connection, table: str, app_role: str) -> None:
    """The networks are found by address before the network is known. After that, only its own."""
    _protect(connection, table, app_role, "SELECT, INSERT, UPDATE")
    _policy(connection, table, "tenant", _only("id"))
    _policy(connection, table, "find", f"FOR SELECT USING ({_CURRENT} IS NULL)")


def share_table(connection: Connection, table: str, app_role: str) -> None:
    """For a general table that is the same in every network. The server only reads it."""
    quote = connection.dialect.identifier_preparer.quote
    connection.execute(text(f"GRANT SELECT ON {quote(table)} TO {quote(app_role)}"))

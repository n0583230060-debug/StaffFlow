"""10.8: a new table without organization_id or row-level security fails here."""

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Connection, Engine, text

from app.infrastructure.db.base import Base, OfOrganization
from app.infrastructure.settings import get_settings

# general tables (6). the network table is protected by its own id
WITHOUT_ORGANIZATION = {"organization", "permission", "alembic_version"}
WITHOUT_RLS = {"permission", "alembic_version"}
# a row that never changes has only these of the shared fields
APPEND_ONLY = {"audit_log"}
SHARED = {
    "id",
    "created_at",
    "created_by",
    "updated_at",
    "updated_by",
    "deleted_at",
    "version",
}


def problems(conn: Connection) -> set[str]:
    """What is missing in any table of the real database."""
    found: set[str] = set()
    tables = conn.execute(
        text(
            """
            SELECT c.relname, c.relrowsecurity,
                   ARRAY(SELECT attname::text FROM pg_attribute
                         WHERE attrelid = c.oid AND attnum > 0 AND NOT attisdropped) AS columns,
                   -- one open policy is enough to show every row, so each of them is checked
                   (SELECT bool_and(concat(pg_get_expr(polqual, polrelid),
                                           pg_get_expr(polwithcheck, polrelid))
                                    LIKE '%app.organization_id%')
                    FROM pg_policy WHERE polrelid = c.oid) AS by_network,
                   has_table_privilege(:app, c.oid, 'DELETE, TRUNCATE') AS can_delete,
                   has_table_privilege(:app, c.oid, 'UPDATE') AS can_update
            FROM pg_class c
            WHERE c.relnamespace = 'public'::regnamespace AND c.relkind IN ('r', 'p')
            """
        ),
        {"app": get_settings().app_db_user},
    )
    for t in tables:
        if t.relname not in WITHOUT_ORGANIZATION and "organization_id" not in t.columns:
            found.add(f"{t.relname}: no organization_id")
        if t.relname not in WITHOUT_RLS and not (t.relrowsecurity and t.by_network):
            found.add(f"{t.relname}: no row-level security")
        if t.relname not in APPEND_ONLY | {"alembic_version"} and not set(t.columns) >= SHARED:
            found.add(f"{t.relname}: shared fields are missing")
        if t.can_delete or (t.relname in APPEND_ONLY and t.can_update):
            found.add(f"{t.relname}: the server may delete or change rows")
    return found


def test_every_table_belongs_to_a_network_and_is_protected(owner_engine: Engine) -> None:
    with owner_engine.connect() as conn:
        assert problems(conn) == set()


def test_a_table_that_was_forgotten_is_found(owner_engine: Engine) -> None:
    with owner_engine.connect() as conn:
        conn.execute(text("CREATE TABLE forgotten (id uuid)"))
        conn.execute(text("CREATE TABLE unprotected (LIKE staff)"))

        assert problems(conn) == {
            "forgotten: no organization_id",
            "forgotten: no row-level security",
            "forgotten: shared fields are missing",
            "unprotected: no row-level security",
        }
        conn.rollback()


def test_an_open_policy_is_found(owner_engine: Engine) -> None:
    with owner_engine.connect() as conn:
        conn.execute(text("CREATE POLICY open ON staff USING (true)"))

        assert problems(conn) == {"staff: no row-level security"}
        conn.rollback()


def test_the_global_filter_covers_every_table_of_a_network() -> None:
    missed = [
        m.class_.__name__
        for m in Base.registry.mappers
        if "organization_id" in m.columns and not issubclass(m.class_, OfOrganization)
    ]

    assert missed == []


def test_every_link_stays_inside_the_network() -> None:
    """The database checks a link without row-level security, so the link itself holds the network:
    tenant_fk and not a plain ForeignKey."""
    plain = [
        str(fk.name)
        for table in Base.metadata.tables.values()
        for fk in table.foreign_key_constraints
        if "organization_id" in fk.referred_table.columns
        and "organization_id" not in fk.column_keys
    ]

    assert plain == []


def test_the_migrations_build_exactly_the_tables_in_the_code(owner_engine: Engine) -> None:
    with owner_engine.connect() as conn:
        assert compare_metadata(MigrationContext.configure(conn), Base.metadata) == []

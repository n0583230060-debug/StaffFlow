"""The network, users, roles, staff and the audit log (6.1, 6.3, 6.4), with row-level security.

Revision: 0002, after 0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.infrastructure.db.tenancy import (
    protect_audit_table,
    protect_organization_table,
    protect_table,
    share_table,
)
from app.infrastructure.settings import get_owner_settings

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "organization",
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("slug", sa.String(), nullable=False),
        sa.Column("logo_key", sa.String(), nullable=True),
        sa.Column("address", sa.String(), nullable=True),
        sa.Column("phone", sa.String(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("registration_number", sa.String(), nullable=True),
        sa.Column(
            "brand_color",
            sa.Enum(
                "purple",
                "blue",
                "green",
                "wine",
                name="brand_color",
                native_enum=False,
                create_constraint=True,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("idle_logout_minutes", sa.Integer(), nullable=False),
        sa.Column("time_zone", sa.String(), nullable=False),
        sa.Column("default_language", sa.String(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "active",
                "frozen",
                "ended",
                name="status",
                native_enum=False,
                create_constraint=True,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "slug ~ '^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$'",
            name=op.f("ck_organization_slug_format"),
        ),
        sa.CheckConstraint(
            "idle_logout_minutes BETWEEN 5 AND 120",
            name=op.f("ck_organization_idle_logout_minutes_range"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_organization")),
        sa.UniqueConstraint("slug", name=op.f("uq_organization_slug")),
    )
    op.create_table(
        "permission",
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_permission")),
        sa.UniqueConstraint("code", name=op.f("uq_permission_code")),
    )
    op.create_table(
        "audit_log",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("entity_name", sa.String(), nullable=False),
        sa.Column("entity_id", sa.Uuid(), nullable=False),
        sa.Column(
            "action",
            sa.Enum(
                "create",
                "update",
                "delete",
                "restore",
                name="action",
                native_enum=False,
                create_constraint=True,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column(
            "old_values", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=True
        ),
        sa.Column(
            "new_values", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=True
        ),
        sa.Column("user_id", sa.Uuid(), nullable=True),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("change_set_id", sa.Uuid(), nullable=True),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_audit_log_organization_id_organization"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_audit_log")),
    )
    op.create_index(
        "ix_audit_log_organization_id_entity_name_entity_id",
        "audit_log",
        ["organization_id", "entity_name", "entity_id"],
        unique=False,
    )
    op.create_index(
        "ix_audit_log_organization_id_timestamp",
        "audit_log",
        ["organization_id", "timestamp"],
        unique=False,
    )
    op.create_table(
        "role",
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_role_organization_id_organization"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_role")),
        sa.UniqueConstraint("id", "organization_id", name=op.f("uq_role_id_organization_id")),
    )
    op.create_index(
        "uq_role_organization_id_name",
        "role",
        ["organization_id", "name"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_table(
        "staff",
        sa.Column(
            "employment_type",
            sa.Enum(
                "permanent",
                "temporary",
                name="employment_type",
                native_enum=False,
                create_constraint=True,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("first_name", sa.String(), nullable=False),
        sa.Column("last_name", sa.String(), nullable=False),
        sa.Column("identity_number", sa.String(), nullable=False),
        sa.Column("phone", sa.String(), nullable=False),
        sa.Column("address", sa.String(), nullable=True),
        sa.Column("birth_date", sa.Date(), nullable=True),
        sa.Column("default_position_id", sa.Uuid(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("notes", sa.String(), nullable=True),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "identity_number ~ '^[0-9]{9}$'", name=op.f("ck_staff_identity_number_format")
        ),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_staff_organization_id_organization"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_staff")),
        sa.UniqueConstraint("id", "organization_id", name=op.f("uq_staff_id_organization_id")),
    )
    op.create_index(
        "uq_staff_organization_id_identity_number",
        "staff",
        ["organization_id", "identity_number"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_table(
        "role_permission",
        sa.Column("role_id", sa.Uuid(), nullable=False),
        sa.Column("permission_code", sa.String(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_role_permission_organization_id_organization"),
        ),
        sa.ForeignKeyConstraint(
            ["permission_code"],
            ["permission.code"],
            name=op.f("fk_role_permission_permission_code_permission"),
        ),
        sa.ForeignKeyConstraint(
            ["role_id", "organization_id"],
            ["role.id", "role.organization_id"],
            name=op.f("fk_role_permission_role_id_role"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_role_permission")),
    )
    op.create_index(
        "uq_role_permission_organization_id_role_id_permission_code",
        "role_permission",
        ["organization_id", "role_id", "permission_code"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_table(
        "staff_employment_period",
        sa.Column("staff_id", sa.Uuid(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("end_reason", sa.String(), nullable=True),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        postgresql.ExcludeConstraint(
            (sa.column("organization_id"), "="),
            (sa.column("staff_id"), "="),
            (sa.text("daterange(start_date, end_date, '[]')"), "&&"),
            where=sa.text("deleted_at IS NULL"),
            using="gist",
            name="ex_staff_employment_period_overlap",
        ),
        sa.CheckConstraint(
            "start_date <= end_date", name=op.f("ck_staff_employment_period_dates_in_order")
        ),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_staff_employment_period_organization_id_organization"),
        ),
        sa.ForeignKeyConstraint(
            ["staff_id", "organization_id"],
            ["staff.id", "staff.organization_id"],
            name=op.f("fk_staff_employment_period_staff_id_staff"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_staff_employment_period")),
    )
    op.create_table(
        "user",
        sa.Column("staff_id", sa.Uuid(), nullable=True),
        sa.Column("display_name", sa.String(), nullable=True),
        sa.Column("username", sa.String(), nullable=True),
        sa.Column("password_hash", sa.String(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("must_change_password", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failed_attempts", sa.Integer(), nullable=False),
        sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("preferred_language", sa.String(), nullable=False),
        sa.Column(
            "theme",
            sa.Enum(
                "light",
                "dark",
                "system",
                name="theme",
                native_enum=False,
                create_constraint=True,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_user_organization_id_organization"),
        ),
        sa.ForeignKeyConstraint(
            ["staff_id", "organization_id"],
            ["staff.id", "staff.organization_id"],
            name=op.f("fk_user_staff_id_staff"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user")),
        sa.UniqueConstraint("id", "organization_id", name=op.f("uq_user_id_organization_id")),
    )
    op.create_index(
        "uq_user_organization_id_staff_id",
        "user",
        ["organization_id", "staff_id"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_index(
        "uq_user_organization_id_username",
        "user",
        ["organization_id", sa.literal_column("lower(username)")],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_table(
        "password_reset_token",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_password_reset_token_organization_id_organization"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "organization_id"],
            ["user.id", "user.organization_id"],
            name=op.f("fk_password_reset_token_user_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_password_reset_token")),
    )
    op.create_index(
        "ix_password_reset_token_organization_id_user_id",
        "password_reset_token",
        ["organization_id", "user_id"],
        unique=False,
    )
    op.create_index(
        "uq_password_reset_token_organization_id_token_hash",
        "password_reset_token",
        ["organization_id", "token_hash"],
        unique=True,
    )
    op.create_table(
        "refresh_token",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(), nullable=False),
        sa.Column(
            "login_method",
            sa.Enum(
                "staff",
                "admin",
                name="login_method",
                native_enum=False,
                create_constraint=True,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_refresh_token_organization_id_organization"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "organization_id"],
            ["user.id", "user.organization_id"],
            name=op.f("fk_refresh_token_user_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_refresh_token")),
    )
    op.create_index(
        "ix_refresh_token_organization_id_user_id",
        "refresh_token",
        ["organization_id", "user_id"],
        unique=False,
    )
    op.create_index(
        "uq_refresh_token_organization_id_token_hash",
        "refresh_token",
        ["organization_id", "token_hash"],
        unique=True,
    )
    op.create_table(
        "user_garden_scope",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("garden_id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_user_garden_scope_organization_id_organization"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "organization_id"],
            ["user.id", "user.organization_id"],
            name=op.f("fk_user_garden_scope_user_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_garden_scope")),
    )
    op.create_index(
        "uq_user_garden_scope_organization_id_user_id_garden_id",
        "user_garden_scope",
        ["organization_id", "user_id", "garden_id"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_table(
        "user_role",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("role_id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organization.id"],
            name=op.f("fk_user_role_organization_id_organization"),
        ),
        sa.ForeignKeyConstraint(
            ["role_id", "organization_id"],
            ["role.id", "role.organization_id"],
            name=op.f("fk_user_role_role_id_role"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id", "organization_id"],
            ["user.id", "user.organization_id"],
            name=op.f("fk_user_role_user_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_role")),
    )
    op.create_index(
        "uq_user_role_organization_id_user_id_role_id",
        "user_role",
        ["organization_id", "user_id", "role_id"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )

    connection = op.get_bind()
    app_role = get_owner_settings().app_db_user
    protect_organization_table(connection, "organization", app_role)
    share_table(connection, "permission", app_role)
    protect_audit_table(connection, "audit_log", app_role)
    for table in (
        "role",
        "role_permission",
        "staff",
        "staff_employment_period",
        "user",
        "user_role",
        "user_garden_scope",
        "password_reset_token",
        "refresh_token",
    ):
        protect_table(connection, table, app_role)


def downgrade() -> None:
    op.drop_index(
        "uq_user_role_organization_id_user_id_role_id",
        table_name="user_role",
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_table("user_role")
    op.drop_index(
        "uq_user_garden_scope_organization_id_user_id_garden_id",
        table_name="user_garden_scope",
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_table("user_garden_scope")
    op.drop_index("uq_refresh_token_organization_id_token_hash", table_name="refresh_token")
    op.drop_index("ix_refresh_token_organization_id_user_id", table_name="refresh_token")
    op.drop_table("refresh_token")
    op.drop_index(
        "uq_password_reset_token_organization_id_token_hash", table_name="password_reset_token"
    )
    op.drop_index(
        "ix_password_reset_token_organization_id_user_id", table_name="password_reset_token"
    )
    op.drop_table("password_reset_token")
    op.drop_index(
        "uq_user_organization_id_username",
        table_name="user",
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_index(
        "uq_user_organization_id_staff_id",
        table_name="user",
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_table("user")
    op.drop_table("staff_employment_period")
    op.drop_index(
        "uq_role_permission_organization_id_role_id_permission_code",
        table_name="role_permission",
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_table("role_permission")
    op.drop_index(
        "uq_staff_organization_id_identity_number",
        table_name="staff",
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_table("staff")
    op.drop_index(
        "uq_role_organization_id_name",
        table_name="role",
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_table("role")
    op.drop_index("ix_audit_log_organization_id_timestamp", table_name="audit_log")
    op.drop_index("ix_audit_log_organization_id_entity_name_entity_id", table_name="audit_log")
    op.drop_table("audit_log")
    op.drop_table("permission")
    op.drop_table("organization")

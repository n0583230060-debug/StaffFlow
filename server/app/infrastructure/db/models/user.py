"""Users, roles, permissions and login tokens (4, 6.1)."""

import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, Index, func
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.user import LoginMethod, Theme
from app.infrastructure.db.base import (
    AUDIT_HIDDEN,
    AUDIT_SKIPPED,
    NOT_DELETED,
    Entity,
    Record,
    one_of,
    tenant_fk,
    tenant_key,
    unique_in_organization,
)


class User(Entity):
    """User name, password, email and is_active are only for a manager's login. The name and the
    identity number of a staff member are only in Staff."""

    __tablename__ = "user"
    __table_args__ = (
        tenant_key(),
        tenant_fk("staff_id", "staff"),
        # a staff member has one user, also when she is a manager too
        unique_in_organization("user", "staff_id"),
    )

    staff_id: Mapped[uuid.UUID | None]
    display_name: Mapped[str | None]
    username: Mapped[str | None]
    password_hash: Mapped[str | None] = mapped_column(info=AUDIT_HIDDEN)
    email: Mapped[str | None]
    must_change_password: Mapped[bool] = mapped_column(default=False)
    is_active: Mapped[bool] = mapped_column(default=True)
    last_login_at: Mapped[datetime | None] = mapped_column(info=AUDIT_SKIPPED)
    failed_attempts: Mapped[int] = mapped_column(default=0, info=AUDIT_SKIPPED)
    locked_until: Mapped[datetime | None] = mapped_column(info=AUDIT_SKIPPED)
    preferred_language: Mapped[str] = mapped_column(default="he")
    theme: Mapped[Theme] = mapped_column(one_of(Theme, "theme"), default=Theme.SYSTEM)


# unique in the network, whatever the case of the letters
Index(
    "uq_user_organization_id_username",
    User.organization_id,
    func.lower(User.username),
    unique=True,
    postgresql_where=NOT_DELETED,
)


class Role(Entity):
    __tablename__ = "role"
    __table_args__ = (
        tenant_key(),
        unique_in_organization("role", "name"),
    )

    name: Mapped[str]


class Permission(Record):
    """A general table: the same permissions in every network, so it has no audit rows."""

    __tablename__ = "permission"
    __audited__ = False

    code: Mapped[str] = mapped_column(unique=True)
    description: Mapped[str]


class RolePermission(Entity):
    __tablename__ = "role_permission"
    __table_args__ = (
        tenant_fk("role_id", "role"),
        unique_in_organization("role_permission", "role_id", "permission_code"),
    )

    role_id: Mapped[uuid.UUID]
    permission_code: Mapped[str] = mapped_column(ForeignKey("permission.code"))


class UserRole(Entity):
    __tablename__ = "user_role"
    __table_args__ = (
        tenant_fk("user_id", "user"),
        tenant_fk("role_id", "role"),
        unique_in_organization("user_role", "user_id", "role_id"),
    )

    user_id: Mapped[uuid.UUID]
    role_id: Mapped[uuid.UUID]


class UserGardenScope(Entity):
    """Phase 2. Empty means every garden."""

    __tablename__ = "user_garden_scope"
    __table_args__ = (
        tenant_fk("user_id", "user"),
        unique_in_organization("user_garden_scope", "user_id", "garden_id"),
    )

    user_id: Mapped[uuid.UUID]
    # linked to the garden table when 1b-05 makes it
    garden_id: Mapped[uuid.UUID]


class PasswordResetToken(Entity):
    __tablename__ = "password_reset_token"
    __table_args__ = (
        tenant_fk("user_id", "user"),
        Index("ix_password_reset_token_organization_id_user_id", "organization_id", "user_id"),
        Index(
            "uq_password_reset_token_organization_id_token_hash",
            "organization_id",
            "token_hash",
            unique=True,
        ),
    )
    __audited__ = False

    user_id: Mapped[uuid.UUID]
    token_hash: Mapped[str] = mapped_column(info=AUDIT_HIDDEN)
    expires_at: Mapped[datetime]
    used_at: Mapped[datetime | None]


class RefreshToken(Entity):
    __tablename__ = "refresh_token"
    __table_args__ = (
        tenant_fk("user_id", "user"),
        Index("ix_refresh_token_organization_id_user_id", "organization_id", "user_id"),
        Index(
            "uq_refresh_token_organization_id_token_hash",
            "organization_id",
            "token_hash",
            unique=True,
        ),
    )
    __audited__ = False

    user_id: Mapped[uuid.UUID]
    token_hash: Mapped[str] = mapped_column(info=AUDIT_HIDDEN)
    login_method: Mapped[LoginMethod] = mapped_column(one_of(LoginMethod, "login_method"))
    expires_at: Mapped[datetime]
    revoked_at: Mapped[datetime | None]

"""Every table. A new module is added here, so migrations and tests see its tables."""

from app.infrastructure.db.models.audit import AuditLog
from app.infrastructure.db.models.organization import Organization
from app.infrastructure.db.models.staff import Staff, StaffEmploymentPeriod
from app.infrastructure.db.models.user import (
    PasswordResetToken,
    Permission,
    RefreshToken,
    Role,
    RolePermission,
    User,
    UserGardenScope,
    UserRole,
)

__all__ = [
    "AuditLog",
    "Organization",
    "PasswordResetToken",
    "Permission",
    "RefreshToken",
    "Role",
    "RolePermission",
    "Staff",
    "StaffEmploymentPeriod",
    "User",
    "UserGardenScope",
    "UserRole",
]

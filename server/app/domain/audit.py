"""What the audit log records (6.4)."""

from enum import StrEnum


class AuditAction(StrEnum):
    CREATE = "create"
    UPDATE = "update"
    # a soft delete, and its undo
    DELETE = "delete"
    RESTORE = "restore"

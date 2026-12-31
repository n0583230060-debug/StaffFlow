"""Permissions and roles (4). The one place where they are written: the migrations copy them into
the permission table, a new network gets its roles from here, and the client reads the codes from
OpenAPI. A check is always by permission, never by role."""

from collections.abc import Mapping
from enum import StrEnum


class Permission(StrEnum):
    """What a user may do. A code that ends with .own is limited to the user's own data."""

    GARDENS_VIEW = "gardens.view"
    GARDENS_EDIT = "gardens.edit"
    STAFF_VIEW = "staff.view"
    STAFF_EDIT = "staff.edit"
    STAFF_PRIVATE = "staff.private"
    SCHEDULE_VIEW = "schedule.view"
    SCHEDULE_VIEW_OWN = "schedule.view.own"
    SCHEDULE_EDIT = "schedule.edit"
    ABSENCE_DOCUMENTS = "absence.documents"
    ABSENCE_DOCUMENTS_OWN = "absence.documents.own"
    DOCUMENTS_DELETE = "documents.delete"
    REQUESTS_APPROVE = "requests.approve"
    REQUESTS_CREATE = "requests.create"
    REPORTS_VIEW = "reports.view"
    REPORTS_VIEW_OWN = "reports.view.own"
    SETTINGS_MANAGE = "settings.manage"
    USERS_MANAGE = "users.manage"
    MONTHS_LOCK = "months.lock"


class RoleName(StrEnum):
    """What is saved in role.name. A fixed code, so code can find the role. A screen that shows a
    role translates it."""

    ADMIN = "admin"
    STAFF = "staff"
    # added to a manager who may open bank details and personal documents
    STAFF_PRIVATE = "staff_private"


ROLE_PERMISSIONS: Mapping[RoleName, frozenset[Permission]] = {
    RoleName.ADMIN: frozenset(
        {
            Permission.GARDENS_VIEW,
            Permission.GARDENS_EDIT,
            Permission.STAFF_VIEW,
            Permission.STAFF_EDIT,
            Permission.SCHEDULE_VIEW,
            Permission.SCHEDULE_EDIT,
            Permission.ABSENCE_DOCUMENTS,
            Permission.DOCUMENTS_DELETE,
            Permission.REQUESTS_APPROVE,
            Permission.REPORTS_VIEW,
            Permission.SETTINGS_MANAGE,
            Permission.USERS_MANAGE,
            Permission.MONTHS_LOCK,
        }
    ),
    RoleName.STAFF: frozenset(
        {
            Permission.SCHEDULE_VIEW_OWN,
            Permission.ABSENCE_DOCUMENTS_OWN,
            Permission.REQUESTS_CREATE,
            Permission.REPORTS_VIEW_OWN,
        }
    ),
    RoleName.STAFF_PRIVATE: frozenset({Permission.STAFF_PRIVATE}),
}

# for whoever reads the table. no screen shows them
DESCRIPTIONS: Mapping[Permission, str] = {
    Permission.GARDENS_VIEW: "See every garden",
    Permission.GARDENS_EDIT: "Add and change gardens",
    Permission.STAFF_VIEW: "See every staff member",
    Permission.STAFF_EDIT: "Add and change staff members",
    Permission.STAFF_PRIVATE: "Open bank details and personal documents of staff members",
    Permission.SCHEDULE_VIEW: "See the schedule of everyone",
    Permission.SCHEDULE_VIEW_OWN: "See the user's own schedule",
    Permission.SCHEDULE_EDIT: "Change assignments, absences and replacements",
    Permission.ABSENCE_DOCUMENTS: "Open absence documents of everyone",
    Permission.ABSENCE_DOCUMENTS_OWN: "Open documents of the user's own absences",
    Permission.DOCUMENTS_DELETE: "Delete and restore documents",
    Permission.REQUESTS_APPROVE: "Approve or refuse requests",
    Permission.REQUESTS_CREATE: "Send a request",
    Permission.REPORTS_VIEW: "See the reports of everyone",
    Permission.REPORTS_VIEW_OWN: "See the user's own report",
    Permission.SETTINGS_MANAGE: "Change settings, import from Excel and read the audit log",
    Permission.USERS_MANAGE: "Manage users",
    Permission.MONTHS_LOCK: "Lock and unlock a month",
}

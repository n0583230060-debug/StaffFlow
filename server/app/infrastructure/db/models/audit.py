"""The audit log (6.4). Only audit.py writes here. A row never changes and is never deleted, so
it has no fields for that, and the server's database user may only add rows and read them."""

import uuid
from datetime import datetime

from sqlalchemy import Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.audit import AuditAction
from app.infrastructure.db.base import Base, OfOrganization, one_of

type Json = str | int | float | bool | list[Json] | dict[str, Json] | None


class AuditLog(OfOrganization, Base):
    __tablename__ = "audit_log"
    __table_args__ = (
        Index("ix_audit_log_organization_id_timestamp", "organization_id", "timestamp"),
        Index(
            "ix_audit_log_organization_id_entity_name_entity_id",
            "organization_id",
            "entity_name",
            "entity_id",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    # the table name, such as staff
    entity_name: Mapped[str]
    entity_id: Mapped[uuid.UUID]
    action: Mapped[AuditAction] = mapped_column(one_of(AuditAction, "action"))
    old_values: Mapped[dict[str, Json] | None] = mapped_column(JSONB(none_as_null=True))
    new_values: Mapped[dict[str, Json] | None] = mapped_column(JSONB(none_as_null=True))
    # empty when the system made the change
    user_id: Mapped[uuid.UUID | None]
    timestamp: Mapped[datetime]
    # linked to the change set table when 1b-03 makes it
    change_set_id: Mapped[uuid.UUID | None]

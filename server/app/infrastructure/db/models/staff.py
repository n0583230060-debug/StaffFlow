"""Staff members, permanent and temporary in one table, and their employment periods (6.3)."""

import uuid
from datetime import date

from sqlalchemy import CheckConstraint, column, func, text
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.staff import EmploymentType
from app.infrastructure.db.base import (
    AUDIT_HIDDEN,
    NOT_DELETED,
    Entity,
    one_of,
    tenant_fk,
    tenant_key,
    unique_in_organization,
)


class Staff(Entity):
    __tablename__ = "staff"
    __table_args__ = (
        tenant_key(),
        CheckConstraint("identity_number ~ '^[0-9]{9}$'", name="identity_number_format"),
        # also against inactive staff. a row that was deleted does not count (6.5)
        unique_in_organization("staff", "identity_number"),
    )

    employment_type: Mapped[EmploymentType] = mapped_column(
        one_of(EmploymentType, "employment_type")
    )
    first_name: Mapped[str]
    last_name: Mapped[str]
    # the value of an IdentityNumber
    identity_number: Mapped[str] = mapped_column(info=AUDIT_HIDDEN)
    phone: Mapped[str]
    address: Mapped[str | None]
    birth_date: Mapped[date | None]
    # linked to the position table when 1b-02 makes it
    default_position_id: Mapped[uuid.UUID | None]
    email: Mapped[str | None]
    notes: Mapped[str | None]


class StaffEmploymentPeriod(Entity):
    """The status of a staff member is computed from these rows and never saved."""

    __tablename__ = "staff_employment_period"
    __table_args__ = (
        tenant_fk("staff_id", "staff"),
        CheckConstraint("start_date <= end_date", name="dates_in_order"),
        ExcludeConstraint(
            (column("organization_id"), "="),
            (column("staff_id"), "="),
            (func.daterange(column("start_date"), column("end_date"), text("'[]'")), "&&"),
            name="ex_staff_employment_period_overlap",
            where=NOT_DELETED,
        ),
    )

    staff_id: Mapped[uuid.UUID]
    start_date: Mapped[date]
    end_date: Mapped[date | None]
    end_reason: Mapped[str | None]

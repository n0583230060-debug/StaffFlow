"""The base of every table (6): shared fields, constraint names and optimistic locking."""

import uuid
from datetime import datetime
from enum import StrEnum
from typing import Any, ClassVar

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    MetaData,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column

# one naming rule for every constraint and index, so migrations can find them by name.
# an exclusion constraint has no automatic name: write ex_<table>_<what> by hand
NAMING_CONVENTION = {
    "pk": "pk_%(table_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
}

# for a rule that a deleted row does not take part in
NOT_DELETED = text("deleted_at IS NULL")

# how the audit log treats a column (6.4): mapped_column(info=AUDIT_HIDDEN)
AUDIT = "audit"
# the log says that the value changed, and shows *** instead of it
AUDIT_HIDDEN = {AUDIT: "hidden"}
# not shown: a technical value, or a field that the log itself has. a change of nothing else
# writes no row
AUDIT_SKIPPED = {AUDIT: "skipped"}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    # every moment is stored with its time zone
    type_annotation_map: ClassVar[dict[type, object]] = {datetime: DateTime(timezone=True)}


class Record(Base):
    """The shared fields. A table of one network inherits Entity, not this.

    The fields are filled on save in session.py, never by hand. Version rises on every update,
    and an update made from an old version fails with CONCURRENCY_CONFLICT.
    """

    __abstract__ = True
    # False only for technical tables that the audit log leaves out (6.4)
    __audited__: ClassVar[bool] = True

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7, info=AUDIT_SKIPPED)
    created_at: Mapped[datetime] = mapped_column(info=AUDIT_SKIPPED)
    # empty when the system made the change, for example the worker
    created_by: Mapped[uuid.UUID | None] = mapped_column(info=AUDIT_SKIPPED)
    updated_at: Mapped[datetime] = mapped_column(info=AUDIT_SKIPPED)
    updated_by: Mapped[uuid.UUID | None] = mapped_column(info=AUDIT_SKIPPED)
    # soft delete: empty means not deleted. the log writes it as its own action
    deleted_at: Mapped[datetime | None] = mapped_column(info=AUDIT_SKIPPED)
    version: Mapped[int] = mapped_column(info=AUDIT_SKIPPED)

    @declared_attr.directive
    def __mapper_args__(cls) -> dict[str, Any]:  # Any: the type SQLAlchemy gives mapper args
        return {"version_id_col": cls.__table__.c.version}


class OfOrganization:
    """A row that belongs to one network. The global filter in session.py works on this class."""

    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organization.id"), info=AUDIT_SKIPPED
    )


class Entity(OfOrganization, Record):
    """Every data table inherits this. Names are snake_case here and in the database.

    organization_id is filled on save from the session, like the other shared fields.
    """

    __abstract__ = True


def tenant_key() -> UniqueConstraint:
    """Goes into __table_args__ of a table that tenant_fk points to."""
    return UniqueConstraint("id", "organization_id")


def tenant_fk(column: str, table: str) -> ForeignKeyConstraint:
    """A link to a row of the same network. The database refuses a link to another network."""
    return ForeignKeyConstraint(
        [column, "organization_id"], [f"{table}.id", f"{table}.organization_id"]
    )


def unique_in_organization(table: str, *columns: str) -> Index:
    """No two rows of one network with the same values. A deleted row does not count (6.5)."""
    return Index(
        f"uq_{table}_{'_'.join(('organization_id', *columns))}",
        "organization_id",
        *columns,
        unique=True,
        postgresql_where=NOT_DELETED,
    )


def one_of(values: type[StrEnum], name: str) -> Enum:
    """A column with a closed list of values, stored as text and checked by the database."""
    return Enum(
        values,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=30,
        values_callable=lambda members: [m.value for m in members],
    )

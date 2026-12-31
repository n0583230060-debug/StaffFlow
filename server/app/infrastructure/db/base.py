"""The base of every table (6): shared fields, constraint names and optimistic locking."""

import uuid
from datetime import datetime
from typing import Any, ClassVar

from sqlalchemy import DateTime, MetaData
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


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    # every moment is stored with its time zone
    type_annotation_map: ClassVar[dict[type, object]] = {datetime: DateTime(timezone=True)}


class Entity(Base):
    """Every data table inherits this. Names are snake_case here and in the database.

    The fields are filled on save in session.py, never by hand. Version rises on every update,
    and an update made from an old version fails with CONCURRENCY_CONFLICT.
    """

    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    organization_id: Mapped[uuid.UUID]
    created_at: Mapped[datetime]
    # empty when the system made the change, for example the worker
    created_by: Mapped[uuid.UUID | None]
    updated_at: Mapped[datetime]
    updated_by: Mapped[uuid.UUID | None]
    # soft delete: empty means not deleted
    deleted_at: Mapped[datetime | None]
    version: Mapped[int]

    @declared_attr.directive
    def __mapper_args__(cls) -> dict[str, Any]:  # Any: the type SQLAlchemy gives mapper args
        return {"version_id_col": cls.__table__.c.version}

"""The audit log (6.4), written in one place: every save adds one row for each changed record.

session.py calls remember before each flush and write after it. No other code writes to audit_log.
"""

import uuid
from datetime import date, datetime, time
from enum import Enum

from sqlalchemy import Table, insert, inspect, select
from sqlalchemy.orm import Session
from sqlalchemy.orm.base import NO_VALUE

from app.domain.audit import AuditAction
from app.infrastructure.db.base import AUDIT, AUDIT_HIDDEN, AUDIT_SKIPPED, Entity, Record
from app.infrastructure.db.models.audit import AuditLog, Json
from app.infrastructure.db.models.organization import Organization

HIDDEN = "***"
_BEFORE = "audit_before"

type _Values = dict[str, object]


def _table(record: Record) -> Table:
    table = inspect(type(record)).local_table
    assert isinstance(table, Table)
    return table


def _saved_values(session: Session, record: Record) -> _Values:
    """What the database holds now, before this save."""
    state = inspect(record)
    values: _Values = {}
    for column in _table(record).columns:
        # committed_state holds the old value of a changed attribute
        value = state.committed_state.get(column.key, state.dict.get(column.key, NO_VALUE))
        if value is NO_VALUE:
            # changed without being read first, so the old value was never loaded
            row = session.connection().execute(
                select(_table(record)).where(_table(record).c.id == record.id)
            )
            # no row: someone else changed it, and the save is about to fail
            return dict(row.mappings().one_or_none() or {})
        values[column.key] = value
    return values


def remember(session: Session) -> None:
    session.info[_BEFORE] = [
        (record, _saved_values(session, record))
        for record in session.dirty
        if isinstance(record, Record) and record.__audited__ and session.is_modified(record)
    ]


def _plain(value: object) -> Json:
    """The value as JSON. An unknown type stops the save, so it is noticed in development."""
    if isinstance(value, Enum):
        return _plain(value.value)
    if value is None or isinstance(value, str | int | float):
        return value
    if isinstance(value, date | datetime | time):
        return value.isoformat()
    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_plain(v) for v in value]
    raise TypeError(f"the audit log cannot write a {type(value).__name__}")


def _shown(record: Record, values: _Values) -> dict[str, Json]:
    """The values as the log keeps them: without technical ones, and with *** for hidden ones."""
    shown: dict[str, Json] = {}
    for column in _table(record).columns:
        if column.key not in values or column.info.get(AUDIT) == AUDIT_SKIPPED[AUDIT]:
            continue
        value = values[column.key]
        hidden = column.info.get(AUDIT) == AUDIT_HIDDEN[AUDIT] and value is not None
        shown[column.key] = HIDDEN if hidden else _plain(value)
    return shown


def _filled(values: dict[str, Json]) -> dict[str, Json]:
    return {k: v for k, v in values.items() if v is not None}


def _row(
    record: Record, action: AuditAction, old: _Values | None, new: _Values | None
) -> dict[str, object]:
    if isinstance(record, Organization):
        organization_id = record.id
    else:
        assert isinstance(record, Entity)
        organization_id = record.organization_id
    whole = action is not AuditAction.UPDATE
    old_shown = None if old is None else _shown(record, old)
    new_shown = None if new is None else _shown(record, new)
    return {
        "organization_id": organization_id,
        "entity_name": _table(record).name,
        "entity_id": record.id,
        "action": action,
        "old_values": _filled(old_shown) if whole and old_shown else old_shown,
        "new_values": _filled(new_shown) if whole and new_shown else new_shown,
    }


def _change(record: Record, before: _Values) -> dict[str, object] | None:
    """The row of an update, or None when only technical values changed."""
    # an attribute that is not loaded was not changed
    after = {**before, **{k: v for k, v in inspect(record).dict.items() if k in before}}
    if before.get("deleted_at") is None and after.get("deleted_at") is not None:
        return _row(record, AuditAction.DELETE, before, None)
    if before.get("deleted_at") is not None and after.get("deleted_at") is None:
        return _row(record, AuditAction.RESTORE, None, after)
    changed = {
        c.key
        for c in _table(record).columns
        if c.info.get(AUDIT) != AUDIT_SKIPPED[AUDIT] and before.get(c.key) != after.get(c.key)
    }
    if not changed:
        return None
    return _row(
        record,
        AuditAction.UPDATE,
        {k: before.get(k) for k in changed},
        {k: after.get(k) for k in changed},
    )


def write(session: Session, now: datetime, user_id: uuid.UUID | None) -> None:
    rows = [
        # an attribute that was never set is empty in the database too
        _row(record, AuditAction.CREATE, None, dict(inspect(record).dict))
        for record in session.new
        if isinstance(record, Record) and record.__audited__
    ]
    for record, before in session.info.pop(_BEFORE, []):
        row = _change(record, before)
        if row is not None:
            rows.append(row)
    if rows:
        session.connection().execute(
            insert(AuditLog), [{**row, "user_id": user_id, "timestamp": now} for row in rows]
        )

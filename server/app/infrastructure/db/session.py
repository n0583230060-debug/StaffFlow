"""Opening sessions, and the one place where every save fills the shared fields and the audit log,
and every query is limited to one network (10.8)."""

import uuid
from functools import lru_cache

from sqlalchemy import URL, Connection, Engine, create_engine, event
from sqlalchemy.orm import (
    ORMExecuteState,
    Session,
    SessionTransaction,
    sessionmaker,
    with_loader_criteria,
)
from sqlalchemy.orm.exc import StaleDataError
from sqlalchemy.orm.session import JoinTransactionMode

from app.application.clock import Clock
from app.domain.errors import AppError, ErrorCode, ErrorKind
from app.infrastructure.clock import SystemClock
from app.infrastructure.db import audit
from app.infrastructure.db.base import Entity, OfOrganization, Record
from app.infrastructure.db.tenancy import USE_ORGANIZATION
from app.infrastructure.settings import get_settings

CLOCK = "clock"
ACTOR = "actor_id"
ORGANIZATION = "organization_id"
# no network has this id, so a session without a network sees nothing
_NO_ORGANIZATION = uuid.UUID(int=0)


def make_engine(url: URL) -> Engine:
    # without it, the message of a database error holds the values of the row
    return create_engine(url, pool_pre_ping=True, hide_parameters=True)


def make_session_factory(
    bind: Engine | Connection,
    clock: Clock,
    join_transaction_mode: JoinTransactionMode = "conditional_savepoint",
) -> sessionmaker[Session]:
    """Tests bind to a connection inside a transaction, and pass create_savepoint."""
    return sessionmaker(bind=bind, info={CLOCK: clock}, join_transaction_mode=join_transaction_mode)


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    """One for the whole process: the server, or a command. Tests replace it."""
    return make_session_factory(make_engine(get_settings().app_database_url()), SystemClock())


def set_actor(session: Session, actor_id: uuid.UUID | None) -> None:
    """Who is saving. Empty for changes the system makes."""
    session.info[ACTOR] = actor_id


def set_organization(session: Session, organization_id: uuid.UUID) -> None:
    """Which network the session works in. Set once, and never changed after that."""
    if session.in_nested_transaction():
        # undoing the savepoint would undo the setting in the database, and not here
        raise RuntimeError("set the organization before begin_nested")
    if session.info.setdefault(ORGANIZATION, organization_id) != organization_id:
        raise RuntimeError("the session already works in another organization")
    if session.in_transaction():
        _tell_database(session, session.connection())


def _tell_database(session: Session, connection: Connection) -> None:
    organization_id = session.info.get(ORGANIZATION)
    # an empty value also covers what an earlier session left on the same connection
    connection.execute(
        USE_ORGANIZATION, {"organization_id": str(organization_id) if organization_id else ""}
    )


@event.listens_for(Session, "after_begin")
def _start_transaction(session: Session, _: SessionTransaction, connection: Connection) -> None:
    _tell_database(session, connection)


@event.listens_for(Session, "do_orm_execute")
def _only_this_organization(state: ORMExecuteState) -> None:
    if state.is_insert or state.is_update or state.is_delete:
        # they would skip Version, the shared fields and the audit log
        raise RuntimeError("change records through the session, not with a bulk statement")
    if state.is_select and not state.is_column_load:
        organization_id = state.session.info.get(ORGANIZATION, _NO_ORGANIZATION)
        state.statement = state.statement.options(
            with_loader_criteria(
                OfOrganization,
                lambda cls: cls.organization_id == organization_id,
                include_aliases=True,
            )
        )


@event.listens_for(Session, "before_flush")
def _fill_shared_fields(session: Session, *_: object) -> None:
    clock = session.info.get(CLOCK)
    if clock is None:
        raise RuntimeError("a session must be made by make_session_factory, with a Clock")
    if any(isinstance(obj, Record) for obj in session.deleted):
        raise RuntimeError("records are not deleted. set deleted_at (soft delete)")
    now = clock.now()
    actor = session.info.get(ACTOR)
    for obj in session.new:
        if isinstance(obj, Entity) and obj.organization_id is None:
            obj.organization_id = session.info.get(ORGANIZATION, _NO_ORGANIZATION)
        if isinstance(obj, Record):
            obj.created_at = obj.updated_at = now
            obj.created_by = obj.updated_by = actor
    for obj in session.dirty:
        if isinstance(obj, Record) and session.is_modified(obj):
            obj.updated_at = now
            obj.updated_by = actor
    audit.remember(session)


@event.listens_for(Session, "after_flush")
def _write_audit_log(session: Session, _: object) -> None:
    audit.write(session, session.info[CLOCK].now(), session.info.get(ACTOR))


def check_version(record: Record, version: int) -> None:
    """The screen sends the version it was opened with. If the row was saved since:
    CONCURRENCY_CONFLICT, before anything is changed."""
    if record.version != version:
        raise AppError(ErrorCode.CONCURRENCY_CONFLICT, ErrorKind.CONFLICT)


def flush(session: Session) -> None:
    """Writes the changes. Someone else saved the row in the meantime: CONCURRENCY_CONFLICT.

    Call it before every commit: a bare commit flushes too, and its conflict would answer 500.
    On a conflict the whole unit of work is rolled back, not only the stale row.
    """
    try:
        session.flush()
    except StaleDataError:
        session.rollback()
        raise AppError(ErrorCode.CONCURRENCY_CONFLICT, ErrorKind.CONFLICT) from None

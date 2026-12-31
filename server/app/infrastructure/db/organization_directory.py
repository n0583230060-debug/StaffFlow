"""Finds a network before the session works in one. The database then shows all of them."""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.db.models import Organization


class SqlOrganizationDirectory:
    def __init__(self, session: Session) -> None:
        self._session = session

    def only_one(self) -> uuid.UUID | None:
        ids = self._session.scalars(
            select(Organization.id).where(Organization.deleted_at.is_(None)).limit(2)
        ).all()
        return ids[0] if len(ids) == 1 else None

    def by_slug(self, slug: str) -> uuid.UUID | None:
        return self._session.scalar(
            select(Organization.id).where(
                Organization.slug == slug, Organization.deleted_at.is_(None)
            )
        )

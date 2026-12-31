"""Saves a new network, for create_organization. Each part is flushed before the next one, because
the next one links to it."""

import uuid
from collections.abc import Collection, Mapping

from psycopg.errors import UniqueViolation
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application.create_organization import NewOrganization
from app.domain.errors import AppError, ErrorCode, ErrorKind
from app.domain.permission import Permission, RoleName
from app.infrastructure.db.models import Organization, Role, RolePermission, User, UserRole
from app.infrastructure.db.session import flush, set_organization


def role_id(session: Session, name: RoleName) -> uuid.UUID:
    return session.scalars(
        select(Role.id).where(Role.name == name, Role.deleted_at.is_(None))
    ).one()


class SqlOrganizationSetup:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_organization(self, new: NewOrganization) -> None:
        organization = Organization(
            id=uuid.uuid7(),
            name=new.name,
            slug=new.slug,
            brand_color=new.brand_color,
            address=new.address,
            phone=new.phone,
            email=new.email,
            registration_number=new.registration_number,
        )
        set_organization(self._session, organization.id)
        self._session.add(organization)
        try:
            flush(self._session)
        except IntegrityError as error:
            self._session.rollback()
            # the database decides, so two runs at the same moment cannot both succeed
            if (
                isinstance(error.orig, UniqueViolation)
                and error.orig.diag.constraint_name == "uq_organization_slug"
            ):
                raise AppError(ErrorCode.ORGANIZATION_SLUG_TAKEN, ErrorKind.CONFLICT) from None
            raise

    def add_roles(self, roles: Mapping[RoleName, Collection[Permission]]) -> None:
        rows = {name: Role(name=name) for name in roles}
        self._session.add_all(rows.values())
        flush(self._session)
        self._session.add_all(
            RolePermission(role_id=rows[name].id, permission_code=code)
            for name, codes in roles.items()
            for code in sorted(codes)
        )
        flush(self._session)

    def add_manager(
        self, new: NewOrganization, password_hash: str, roles: Collection[RoleName]
    ) -> None:
        user = User(
            display_name=new.manager_name,
            username=new.manager_username,
            email=new.manager_email,
            password_hash=password_hash,
            must_change_password=True,
        )
        self._session.add(user)
        flush(self._session)
        self._session.add_all(
            UserRole(user_id=user.id, role_id=role_id(self._session, name)) for name in roles
        )
        flush(self._session)

"""Which network a request belongs to (10.8). Decided once, before the login, by the address."""

import uuid
from typing import Protocol

from app.domain.errors import AppError, ErrorCode, ErrorKind


class OrganizationDirectory(Protocol):
    def only_one(self) -> uuid.UUID | None:
        """The network, when there is exactly one."""
        ...

    def by_slug(self, slug: str) -> uuid.UUID | None: ...


def slug_of(host: str) -> str:
    """The subdomain: reshet in reshet.site.co.il."""
    return host.split(".", 1)[0].lower()


def find_organization(host: str, directory: OrganizationDirectory) -> uuid.UUID:
    """As long as there is one network, it answers at every address."""
    found = directory.only_one() or directory.by_slug(slug_of(host))
    if found is None:
        raise AppError(ErrorCode.ORGANIZATION_NOT_FOUND, ErrorKind.NOT_FOUND)
    return found

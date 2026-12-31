"""Opens a network: its details, roles, permissions and first manager (10.8). The command uses it
now, and the screen of phase 2 will use it too."""

from collections.abc import Collection, Mapping
from dataclasses import dataclass, field, replace
from typing import Protocol, Self

from app.application.passwords import PasswordHasher, make_password
from app.domain.contact import is_email, is_person_name, is_phone, is_username
from app.domain.errors import AppError, ErrorCode, ErrorKind
from app.domain.organization import BrandColor, is_slug
from app.domain.permission import ROLE_PERMISSIONS, Permission, RoleName

# 6.1: the first manager may also open staff files
FIRST_MANAGER_ROLES = frozenset({RoleName.ADMIN, RoleName.STAFF_PRIVATE})


def _optional(text: str | None) -> str | None:
    return (text or "").strip() or None


@dataclass(frozen=True)
class NewOrganization:
    name: str
    slug: str
    brand_color: BrandColor
    manager_name: str
    manager_username: str
    manager_email: str
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    registration_number: str | None = None

    def trimmed(self) -> Self:
        """Without spaces around the values. An optional value that is left empty is None."""
        return replace(
            self,
            name=self.name.strip(),
            slug=self.slug.strip(),
            manager_name=self.manager_name.strip(),
            manager_username=self.manager_username.strip(),
            manager_email=self.manager_email.strip(),
            address=_optional(self.address),
            phone=_optional(self.phone),
            email=_optional(self.email),
            registration_number=_optional(self.registration_number),
        )


@dataclass(frozen=True)
class FirstLogin:
    username: str
    # shown once, and saved only as a hash
    password: str = field(repr=False)


class OrganizationSetup(Protocol):
    """Saves the parts of a new network."""

    def add_organization(self, new: NewOrganization) -> None:
        """Everything after this belongs to the new network. The address is already in use:
        ORGANIZATION_SLUG_TAKEN."""
        ...

    def add_roles(self, roles: Mapping[RoleName, Collection[Permission]]) -> None: ...

    def add_manager(
        self, new: NewOrganization, password_hash: str, roles: Collection[RoleName]
    ) -> None:
        """A manager who must change the password at the first login."""
        ...


def _short_text(text: str) -> bool:
    return 0 < len(text) <= 100


def _check(new: NewOrganization) -> None:
    good = {
        "name": _short_text(new.name),
        "slug": is_slug(new.slug),
        "address": new.address is None or _short_text(new.address),
        "phone": new.phone is None or is_phone(new.phone),
        "email": new.email is None or is_email(new.email),
        "registration_number": new.registration_number is None
        or (
            _short_text(new.registration_number)
            and new.registration_number.isascii()
            and new.registration_number.isdigit()
        ),
        "manager_name": is_person_name(new.manager_name),
        "manager_username": is_username(new.manager_username),
        "manager_email": is_email(new.manager_email),
    }
    for name, is_good in good.items():
        if not is_good:
            raise AppError(ErrorCode.VALIDATION_FAILED, ErrorKind.VALIDATION, {"field": name})


def create_organization(
    given: NewOrganization, setup: OrganizationSetup, hasher: PasswordHasher
) -> FirstLogin:
    """The caller saves (commit), and only then shows the password."""
    new = given.trimmed()
    _check(new)
    password = make_password()
    setup.add_organization(new)
    setup.add_roles(ROLE_PERMISSIONS)
    setup.add_manager(new, hasher.hash(password), FIRST_MANAGER_ROLES)
    return FirstLogin(new.manager_username, password)

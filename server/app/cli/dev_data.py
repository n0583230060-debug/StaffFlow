"""Made-up data for development:

    docker compose exec api python -m app.cli.dev_data

Adds only what is missing, so it can run again after every task, and never changes what is there.
A task that adds tables also adds its made-up data here and in app/locales/dev_data.json.
"""

import argparse
import sys
import uuid
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.domain.identity_number import IdentityNumber
from app.domain.permission import RoleName
from app.domain.staff import EmploymentType
from app.infrastructure.db.base import Entity
from app.infrastructure.db.models import Staff, StaffEmploymentPeriod, User, UserRole
from app.infrastructure.db.organization_directory import SqlOrganizationDirectory
from app.infrastructure.db.organization_setup import role_id
from app.infrastructure.db.session import flush, get_session_factory, set_organization
from app.infrastructure.settings import Environment, get_settings

FILE = Path(__file__).resolve().parents[1] / "locales" / "dev_data.json"


class DevStaff(BaseModel):
    employment_type: EmploymentType
    first_name: str
    last_name: str
    identity_number: str
    phone: str
    email: str
    address: str
    birth_date: date
    start_date: date


class DevData(BaseModel):
    staff: list[DevStaff]


class Filler:
    """Adds rows that are not there yet, and counts them."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self.added = 0

    def ensure[E: Entity](self, model: type[E], key: dict[str, object], **values: object) -> E:
        """The row with this key. If there is none, it is added with these values."""
        query = select(model).filter_by(**key).where(model.deleted_at.is_(None))
        found = self._session.scalars(query).first()
        if found is not None:
            return found
        new = model(**key, **values)
        self._session.add(new)
        flush(self._session)
        self.added += 1
        return new


def _add_staff(filler: Filler, given: DevStaff, staff_role: uuid.UUID) -> None:
    number = IdentityNumber.parse(given.identity_number).value
    values = given.model_dump(exclude={"identity_number", "start_date"})
    staff = filler.ensure(Staff, {"identity_number": number}, **values)
    filler.ensure(StaffEmploymentPeriod, {"staff_id": staff.id}, start_date=given.start_date)
    # 4: every staff member has a user
    user = filler.ensure(User, {"staff_id": staff.id})
    filler.ensure(UserRole, {"user_id": user.id, "role_id": staff_role})


def _refuse(reason: str) -> int:
    print(f"Nothing was added. {reason}", file=sys.stderr)
    return 1


def run(argv: Sequence[str], factory: sessionmaker[Session], environment: Environment) -> int:
    parser = argparse.ArgumentParser(prog="dev_data", description="Adds made-up data.")
    parser.add_argument("--site", help="the network to fill. needed only when there are several")
    site: str | None = parser.parse_args(argv).site

    if environment is not Environment.DEVELOPMENT:
        return _refuse(f"This command runs only in development, and this is {environment}.")
    data = DevData.model_validate_json(FILE.read_text(encoding="utf-8"))
    with factory() as session:
        directory = SqlOrganizationDirectory(session)
        network = directory.by_slug(site) if site else directory.only_one()
        if network is None:
            return _refuse(
                f"There is no network with this address: --site {site}"
                if site
                else "Open one network with create_organization first."
                " If there are several, choose one with --site."
            )
        set_organization(session, network)
        filler = Filler(session)
        staff_role = role_id(session, RoleName.STAFF)
        for one in data.staff:
            _add_staff(filler, one, staff_role)
        session.commit()
    print(f"The development data is ready. Added: {filler.added} rows")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], get_session_factory(), get_settings().app_env))

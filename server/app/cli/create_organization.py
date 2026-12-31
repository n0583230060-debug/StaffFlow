"""Opens a network with its first manager (10.8):

    docker compose exec api python -m app.cli.create_organization --name ... --site ... --color ...

The first password is printed once. It is not saved and not logged, so nobody can show it again.
Use exec and not run: Docker keeps the output of run in the log of the container.
"""

import argparse
import sys
from collections.abc import Sequence

from sqlalchemy.orm import Session, sessionmaker

from app.application.create_organization import NewOrganization, create_organization
from app.domain.errors import AppError, ErrorCode
from app.domain.organization import BrandColor
from app.infrastructure.db.organization_setup import SqlOrganizationSetup
from app.infrastructure.db.session import flush, get_session_factory
from app.infrastructure.passwords import Argon2Hasher

# for each field: its option, and what a good value looks like
OPTIONS = {
    "name": ("--name", "the name of the network, up to 100 characters"),
    "slug": ("--site", "small English letters, digits and hyphens, for example my-network"),
    "manager_name": ("--manager-name", "letters only, up to 50 characters"),
    "manager_username": ("--manager-username", "3 to 30 English letters and digits"),
    "manager_email": ("--manager-email", "for example name@example.com"),
    "address": ("--address", "up to 100 characters"),
    "phone": ("--phone", "for example 050-0000000"),
    "email": ("--email", "for example name@example.com"),
    "registration_number": ("--registration-number", "digits only"),
}
OPTIONAL = {"address", "phone", "email", "registration_number"}


def _read(argv: Sequence[str]) -> NewOrganization:
    parser = argparse.ArgumentParser(
        prog="create_organization", description="Opens a network with its first manager."
    )
    for name, (option, looks_like) in OPTIONS.items():
        parser.add_argument(option, dest=name, required=name not in OPTIONAL, help=looks_like)
    parser.add_argument(
        "--color", dest="brand_color", required=True, choices=[c.value for c in BrandColor]
    )
    given = vars(parser.parse_args(argv))
    return NewOrganization(**{**given, "brand_color": BrandColor(given["brand_color"])})


def _explain(error: AppError, new: NewOrganization) -> str:
    if error.code == ErrorCode.ORGANIZATION_SLUG_TAKEN:
        return f"There is already a network with this address: --site {new.slug.strip()}"
    if error.code == ErrorCode.VALIDATION_FAILED:
        option, looks_like = OPTIONS[str(error.params["field"])]
        return f"This value is not valid: {option} ({looks_like})"
    return error.code


def run(argv: Sequence[str], factory: sessionmaker[Session]) -> int:
    new = _read(argv)
    with factory() as session:
        try:
            login = create_organization(new, SqlOrganizationSetup(session), Argon2Hasher())
            flush(session)
        except AppError as error:
            print(f"Nothing was created. {_explain(error, new)}", file=sys.stderr)
            return 1
        session.commit()
    print(f"The network was created. Address: {new.slug.strip()}")
    print(f"Username: {login.username}")
    print(f"Password: {login.password}")
    print("The password is shown only now. It must be changed at the first login.")
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], get_session_factory()))

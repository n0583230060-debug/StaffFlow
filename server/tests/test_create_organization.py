"""10.8: one command opens a network with its first manager."""

import json
import re

import pytest
from argon2 import PasswordHasher
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.cli.create_organization import run
from app.domain.permission import RoleName
from app.infrastructure.db.models import (
    AuditLog,
    Organization,
    Role,
    RolePermission,
    User,
    UserRole,
)
from app.infrastructure.db.session import set_organization
from tests.conftest import OpenSession

type Factory = sessionmaker[Session]

GIVEN = {
    "--name": "רשת מומצאת",
    "--site": "made-up",
    "--color": "green",
    "--address": "הדקל 1",
    "--phone": "02-0000000",
    "--email": "office@example.com",
    "--registration-number": "000",
    "--manager-name": "מנהלת מומצאת",
    "--manager-username": "manager",
    "--manager-email": "manager@example.com",
}


def arguments(**changes: str | None) -> list[str]:
    """The options above. None leaves one out."""
    given = {**GIVEN, **{f"--{k.replace('_', '-')}": v for k, v in changes.items()}}
    return [
        part for option, value in given.items() if value is not None for part in (option, value)
    ]


def shown_password(output: str) -> str:
    found = re.findall(r"^Password: (\S+)$", output, re.MULTILINE)
    assert len(found) == 1
    return str(found[0])


@pytest.fixture
def opened(session_factory: Factory, capsys: pytest.CaptureFixture[str]) -> str:
    """What the command printed."""
    assert run(arguments(), session_factory) == 0
    return capsys.readouterr().out


@pytest.fixture
def inside(opened: str, session_factory: Factory, open_session: OpenSession) -> Session:
    """A session in the new network."""
    with session_factory() as session:
        found = session.scalars(select(Organization.id)).one()
    return open_session(found)


def test_the_network_is_saved_with_its_details(inside: Session) -> None:
    network = inside.scalars(select(Organization)).one()

    assert (network.name, network.slug, network.brand_color) == ("רשת מומצאת", "made-up", "green")
    assert (network.address, network.phone) == ("הדקל 1", "02-0000000")
    assert (network.email, network.registration_number) == ("office@example.com", "000")
    assert (network.status, network.idle_logout_minutes) == ("active", 30)


def test_it_has_the_three_roles_and_the_manager_also_opens_staff_files(inside: Session) -> None:
    assert set(inside.scalars(select(Role.name))) == set(RoleName)
    manager = inside.scalars(select(User)).one()
    query = select(Role.name).join(UserRole, UserRole.role_id == Role.id)

    assert set(inside.scalars(query.where(UserRole.user_id == manager.id))) == {
        RoleName.ADMIN,
        RoleName.STAFF_PRIVATE,
    }
    codes = select(RolePermission.permission_code).join(Role, Role.id == RolePermission.role_id)
    assert list(inside.scalars(codes.where(Role.name == RoleName.STAFF_PRIVATE))) == [
        "staff.private"
    ]


def test_the_first_manager_must_change_the_password_at_the_first_login(inside: Session) -> None:
    # 4: the password that was shown is only for the first login
    manager = inside.scalars(select(User)).one()

    assert manager.must_change_password is True
    assert manager.is_active is True
    assert (manager.username, manager.email) == ("manager", "manager@example.com")
    assert (manager.display_name, manager.staff_id) == ("מנהלת מומצאת", None)


def test_the_password_is_shown_once_and_only_its_hash_is_saved(
    opened: str, inside: Session
) -> None:
    password = shown_password(opened)
    manager = inside.scalars(select(User)).one()

    assert "Username: manager" in opened
    assert opened.count(password) == 1
    assert len(password) >= 10
    assert manager.password_hash is not None
    assert manager.password_hash.startswith("$argon2id$")
    assert PasswordHasher().verify(manager.password_hash, password)

    log = [json.dumps([r.old_values, r.new_values]) for r in inside.scalars(select(AuditLog))]
    assert any('"password_hash": "***"' in row for row in log)
    assert not any(password in row or manager.password_hash in row for row in log)


def test_the_password_is_not_in_any_log(
    session_factory: Factory,
    capsys: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("DEBUG")

    assert run(arguments(), session_factory) == 0

    printed = capsys.readouterr()
    password = shown_password(printed.out)
    assert password not in caplog.text
    assert password not in printed.err


def test_every_network_gets_another_password(
    session_factory: Factory, capsys: pytest.CaptureFixture[str]
) -> None:
    passwords = set()
    for site in ("made-up-1", "made-up-2"):
        assert run(arguments(site=site), session_factory) == 0
        passwords.add(shown_password(capsys.readouterr().out))

    assert len(passwords) == 2


def test_a_second_run_with_the_same_address_creates_nothing(
    opened: str,
    session_factory: Factory,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert run(arguments(name="other", manager_username="other"), session_factory) == 1

    printed = capsys.readouterr()
    assert printed.out == ""
    assert printed.err == (
        "Nothing was created. There is already a network with this address: --site made-up\n"
    )
    with session_factory() as session:
        assert list(session.scalars(select(Organization.name))) == ["רשת מומצאת"]
        set_organization(session, session.scalars(select(Organization.id)).one())
        assert session.scalar(select(func.count()).select_from(User)) == 1


def test_the_address_of_a_deleted_network_is_still_taken(
    inside: Session,
    session_factory: Factory,
    capsys: pytest.CaptureFixture[str],
) -> None:
    network = inside.scalars(select(Organization)).one()
    network.deleted_at = network.created_at
    inside.commit()
    capsys.readouterr()

    assert run(arguments(), session_factory) == 1
    assert "--site made-up" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("option", "value"),
    [
        ("name", "  "),
        ("name", "א" * 101),
        ("site", "Not An Address"),
        ("site", "end-"),
        ("phone", "12"),
        ("email", "office"),
        ("address", "א" * 101),
        ("registration_number", "אבג"),
        ("registration_number", "1" * 101),
        ("manager_name", "1234"),
        ("manager_username", "מנהל"),
        ("manager_email", "manager@"),
    ],
)
def test_a_wrong_value_is_named_and_nothing_is_created(
    session_factory: Factory, capsys: pytest.CaptureFixture[str], option: str, value: str
) -> None:
    assert run(arguments(**{option: value}), session_factory) == 1

    printed = capsys.readouterr()
    assert printed.out == ""
    assert f"--{option.replace('_', '-')}" in printed.err
    with session_factory() as session:
        assert session.scalars(select(Organization)).all() == []


def test_the_contact_details_may_be_left_out(session_factory: Factory) -> None:
    # 12: only the name of the network is required
    given = arguments(address=None, phone=None, email=None, registration_number=None)

    assert run(given, session_factory) == 0
    with session_factory() as session:
        network = session.scalars(select(Organization)).one()
        assert (network.address, network.phone, network.email) == (None, None, None)


@pytest.mark.parametrize("option", ["name", "site", "color", "manager_username", "manager_email"])
def test_a_missing_option_is_named(
    session_factory: Factory, capsys: pytest.CaptureFixture[str], option: str
) -> None:
    with pytest.raises(SystemExit) as stopped:
        run(arguments(**{option: None}), session_factory)

    assert stopped.value.code == 2
    assert f"--{option.replace('_', '-')}" in capsys.readouterr().err

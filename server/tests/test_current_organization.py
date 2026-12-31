"""10.8: the network of a request is decided once, by the address, before the login."""

import uuid
from collections.abc import Iterator

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient
from sqlalchemy import Connection, select

from app.api.dependencies import DbSession, get_session_factory
from app.api.main import create_app
from app.infrastructure.db.models import Organization, Staff
from app.infrastructure.db.session import flush, make_session_factory
from tests.conftest import OpenSession
from tests.support import ORG_A, ORG_B, FixedClock, make_organization, make_staff

router = APIRouter(prefix="/api/v1/test")


@router.get("/network")
def network(session: DbSession) -> dict[str, list[str]]:
    # no filter by network anywhere here
    return {
        "networks": [str(i) for i in session.scalars(select(Organization.id))],
        "staff": list(session.scalars(select(Staff.first_name))),
    }


@pytest.fixture
def client(connection: Connection, clock: FixedClock) -> Iterator[TestClient]:
    app = create_app()
    app.include_router(router)
    factory = make_session_factory(connection, clock, join_transaction_mode="create_savepoint")
    app.dependency_overrides[get_session_factory] = lambda: factory
    with TestClient(app) as client:
        yield client


@pytest.fixture
def staff_in_each(open_session: OpenSession, two_organizations: None) -> None:
    for organization_id, name in ((ORG_A, "in-a"), (ORG_B, "in-b")):
        with open_session(organization_id) as session:
            session.add(make_staff(first_name=name))
            flush(session)
            session.commit()


@pytest.mark.parametrize(
    ("host", "organization_id", "name"),
    [
        ("network-a.site.co.il", ORG_A, "in-a"),
        ("Network-B.site.co.il:8443", ORG_B, "in-b"),
    ],
)
def test_each_address_shows_only_its_own_network(
    client: TestClient, staff_in_each: None, host: str, organization_id: uuid.UUID, name: str
) -> None:
    body = client.get("/api/v1/test/network", headers={"host": host}).json()

    assert body == {"networks": [str(organization_id)], "staff": [name]}


@pytest.mark.parametrize("host", ["other.site.co.il", "site.co.il", "localhost", "127.0.0.1"])
def test_with_two_networks_an_unknown_address_is_refused(
    client: TestClient, staff_in_each: None, host: str
) -> None:
    response = client.get("/api/v1/test/network", headers={"host": host})

    assert (response.status_code, response.json()["code"]) == (404, "ORGANIZATION_NOT_FOUND")


def test_a_single_network_answers_at_every_address(
    client: TestClient, open_session: OpenSession
) -> None:
    with open_session(ORG_A) as session:
        session.add(make_organization(ORG_A, "network-a"))
        flush(session)
        session.commit()

    for host in ("localhost:5173", "anything.site.co.il"):
        body = client.get("/api/v1/test/network", headers={"host": host}).json()
        assert body["networks"] == [str(ORG_A)]


def test_before_any_network_is_opened_the_answer_is_a_code(client: TestClient) -> None:
    response = client.get("/api/v1/test/network")

    assert (response.status_code, response.json()["code"]) == (404, "ORGANIZATION_NOT_FOUND")

"""9.2: every error is ProblemDetails with a code. The server sends no text and no internals."""

import re

from fastapi import APIRouter
from fastapi.testclient import TestClient
from httpx2 import Response

from app.api.main import create_app
from app.api.schemas import ApiModel
from app.domain.errors import AppError, ErrorCode, ErrorKind

SECRET = "internal detail 000000018"
HEBREW = re.compile(r"[\u05D0-\u05EA]")


class NewGarden(ApiModel):
    garden_name: str
    child_count: int


router = APIRouter(prefix="/api/v1/test")


@router.post("/validation")
def validation(body: NewGarden) -> NewGarden:
    return body


@router.get("/business")
def business() -> None:
    raise AppError(ErrorCode.CONCURRENCY_CONFLICT, ErrorKind.CONFLICT, {"version": 3})


@router.get("/unexpected")
def unexpected() -> None:
    raise RuntimeError(SECRET)


def client() -> TestClient:
    app = create_app()
    app.include_router(router)
    # the default client fails the test if an error is raised again after the answer
    return TestClient(app)


def assert_problem(response: Response, status: int, code: str) -> dict[str, object]:
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert isinstance(body, dict)
    assert set(body) == {"status", "code", "params", "errors"}
    assert (body["status"], body["code"]) == (status, code)
    assert SECRET not in response.text
    assert "Traceback" not in response.text
    assert not HEBREW.search(response.text)
    return body


def test_a_validation_error_names_each_field_and_does_not_echo_the_input() -> None:
    response = client().post(
        "/api/v1/test/validation", json={"childCount": "many", "note": "000000018"}
    )

    body = assert_problem(response, 422, "VALIDATION_FAILED")
    assert body["params"] == {}
    assert body["errors"] == [
        {"field": "gardenName", "code": "missing"},
        {"field": "childCount", "code": "int_parsing"},
    ]
    assert "many" not in response.text
    assert "000000018" not in response.text


def test_a_business_error_returns_its_code_and_params() -> None:
    body = assert_problem(client().get("/api/v1/test/business"), 409, "CONCURRENCY_CONFLICT")

    assert body["params"] == {"version": 3}
    assert body["errors"] == []


def test_an_unexpected_error_hides_what_went_wrong() -> None:
    body = assert_problem(client().get("/api/v1/test/unexpected"), 500, "INTERNAL_ERROR")

    assert body["params"] == {}
    assert body["errors"] == []


def test_an_unknown_route_returns_the_same_structure() -> None:
    assert_problem(client().get("/api/v1/no-such-route"), 404, "NOT_FOUND")


def test_a_wrong_method_keeps_the_allow_header() -> None:
    response = client().post("/api/v1/health")

    assert_problem(response, 405, "METHOD_NOT_ALLOWED")
    assert "GET" in response.headers["allow"]


def test_api_fields_are_camel_case() -> None:
    response = client().post(
        "/api/v1/test/validation", json={"gardenName": "made-up", "childCount": 12}
    )

    assert response.json() == {"gardenName": "made-up", "childCount": 12}

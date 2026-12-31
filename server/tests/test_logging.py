"""10.7: structured logs. ID numbers, phones, bank details and absence reasons are not written."""

import io
import json
import logging
from collections.abc import Iterator

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.infrastructure.logging import JsonFormatter

ID_NUMBER = "000000018"


@pytest.fixture
def log_output() -> Iterator[io.StringIO]:
    out = io.StringIO()
    handler = logging.StreamHandler(out)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.addHandler(handler)
    old_level = root.level
    root.setLevel(logging.INFO)
    # the test client logs the address it calls. that is the test's own log, not the server's
    client_log = logging.getLogger("httpx2")
    client_level = client_log.level
    client_log.setLevel(logging.WARNING)
    yield out
    root.removeHandler(handler)
    root.setLevel(old_level)
    client_log.setLevel(client_level)


def lines(out: io.StringIO) -> list[dict[str, object]]:
    return [json.loads(line) for line in out.getvalue().splitlines()]


def test_each_log_line_is_json_with_its_fields(log_output: io.StringIO) -> None:
    logging.getLogger("worker").info("message sent", extra={"message_count": 3})

    [line] = lines(log_output)
    assert line["level"] == "INFO"
    assert line["logger"] == "worker"
    assert line["message"] == "message sent"
    assert line["message_count"] == 3
    assert isinstance(line["time"], str)


def test_personal_fields_are_hidden(log_output: io.StringIO) -> None:
    logging.getLogger("test").info(
        "saved",
        extra={
            "id_number": ID_NUMBER,
            "phone": "050-0000000",
            "bank_account": "000123",
            "absence_reason": "made-up reason",
            "new_password": "made-up",
            "first_name": "made-up",
            "staff": {"garden_count": 2, "phone": "050-0000000"},
        },
    )

    [line] = lines(log_output)
    assert ID_NUMBER not in log_output.getvalue()
    assert "050-0000000" not in log_output.getvalue()
    for key in (
        "id_number",
        "phone",
        "bank_account",
        "absence_reason",
        "new_password",
        "first_name",
    ):
        assert line[key] == "***"
    assert line["staff"] == {"garden_count": 2, "phone": "***"}


def test_the_identity_number_is_hidden_in_snake_and_camel_case(log_output: io.StringIO) -> None:
    # 6.3: the Staff field is IdentityNumber
    logging.getLogger("test").info(
        "saved", extra={"identity_number": ID_NUMBER, "staff": {"identityNumber": ID_NUMBER}}
    )

    [line] = lines(log_output)
    assert line["identity_number"] == "***"
    assert line["staff"] == {"identityNumber": "***"}
    assert ID_NUMBER not in log_output.getvalue()


def test_an_error_logs_its_type_and_place_but_not_its_message(log_output: io.StringIO) -> None:
    try:
        raise ValueError(f"bad id {ID_NUMBER}")
    except ValueError:
        logging.getLogger("test").exception("failed")

    [line] = lines(log_output)
    assert line["error"] == "ValueError"
    assert "test_logging.py" in str(line["stack"])
    assert ID_NUMBER not in log_output.getvalue()


router = APIRouter(prefix="/api/v1/test")


@router.get("/staff/{staff_key}")
def staff(staff_key: str) -> dict[str, str]:
    return {"ok": staff_key[:0]}


@router.get("/broken/{staff_key}")
def broken(staff_key: str) -> None:
    raise RuntimeError(f"failed for {staff_key}")


def test_a_request_is_logged_by_its_route_not_its_address(log_output: io.StringIO) -> None:
    app = create_app()
    app.include_router(router)

    TestClient(app).get(f"/api/v1/test/staff/{ID_NUMBER}?phone=0500000000")

    request = next(line for line in lines(log_output) if line["message"] == "request")
    assert request["route"] == "/api/v1/test/staff/{staff_key}"
    assert (request["method"], request["status"]) == ("GET", 200)
    assert isinstance(request["duration_ms"], float)
    assert ID_NUMBER not in log_output.getvalue()
    assert "0500000000" not in log_output.getvalue()


def test_an_unexpected_error_is_logged_without_its_message(log_output: io.StringIO) -> None:
    app = create_app()
    app.include_router(router)

    TestClient(app).get(f"/api/v1/test/broken/{ID_NUMBER}")

    error = next(line for line in lines(log_output) if line["message"] == "unexpected error")
    assert (error["error"], error["route"]) == ("RuntimeError", "/api/v1/test/broken/{staff_key}")
    assert "test_logging.py" in str(error["stack"])
    request = next(line for line in lines(log_output) if line["message"] == "request")
    assert request["status"] == 500
    assert ID_NUMBER not in log_output.getvalue()

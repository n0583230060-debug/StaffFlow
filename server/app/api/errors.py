"""The one handler that turns every error into ProblemDetails (9.2)."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.api.request_log import route_of
from app.api.schemas import FieldError, ProblemDetails
from app.domain.errors import AppError, ErrorCode, ErrorKind, ErrorParam

log = logging.getLogger("api.errors")

STATUS = {
    ErrorKind.VALIDATION: 422,
    ErrorKind.BUSINESS_RULE: 422,
    ErrorKind.NOT_FOUND: 404,
    ErrorKind.CONFLICT: 409,
    ErrorKind.FORBIDDEN: 403,
    ErrorKind.UNAUTHORIZED: 401,
}
HTTP_CODES = {404: ErrorCode.NOT_FOUND, 405: ErrorCode.METHOD_NOT_ALLOWED}
# the part FastAPI puts in front of the field name
_LOCATIONS = {"body", "query", "path", "header", "cookie"}


def problem(
    status: int,
    code: ErrorCode,
    params: dict[str, ErrorParam] | None = None,
    errors: list[FieldError] | None = None,
) -> JSONResponse:
    body = ProblemDetails(status=status, code=code, params=params or {}, errors=errors or [])
    return JSONResponse(
        body.model_dump(mode="json"), status_code=status, media_type="application/problem+json"
    )


def _field(location: tuple[int | str, ...]) -> str:
    parts = list(location)
    if parts and parts[0] in _LOCATIONS:
        parts = parts[1:]
    return ".".join(str(p) for p in parts)


async def _app_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return problem(STATUS[exc.kind], exc.code, exc.params)


async def _validation_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    # only the field and the error type: the input itself may hold personal data
    errors = [FieldError(field=_field(tuple(e["loc"])), code=str(e["type"])) for e in exc.errors()]
    return problem(422, ErrorCode.VALIDATION_FAILED, errors=errors)


async def _http_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, HTTPException)
    response = problem(exc.status_code, HTTP_CODES.get(exc.status_code, ErrorCode.HTTP_ERROR))
    # keeps headers such as Allow on a 405
    response.headers.update(exc.headers or {})
    return response


class CatchUnexpectedErrors:
    """Answers INTERNAL_ERROR for any error no handler took, and does not raise it again.

    Starlette's own fallback raises the error again after answering, and the server then prints
    its message, which may hold personal data. Here the type, stack and route are logged.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = False

        async def watch(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, receive, watch)
        except Exception as exc:
            # the formatter writes the error type and stack, without the message
            log.error(
                "unexpected error",
                exc_info=exc,
                extra={"method": scope["method"], "route": route_of(scope)},
            )
            if not started:
                await problem(500, ErrorCode.INTERNAL_ERROR)(scope, receive, send)


def add_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(HTTPException, _http_error)
    app.add_middleware(CatchUnexpectedErrors)

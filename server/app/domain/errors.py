"""The one error class. It carries a code, never text: the client turns the code into words."""

from collections.abc import Mapping
from enum import StrEnum

type ErrorParam = str | int | float | bool


class ErrorCode(StrEnum):
    VALIDATION_FAILED = "VALIDATION_FAILED"
    NOT_FOUND = "NOT_FOUND"
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
    CONCURRENCY_CONFLICT = "CONCURRENCY_CONFLICT"
    ORGANIZATION_NOT_FOUND = "ORGANIZATION_NOT_FOUND"
    ORGANIZATION_SLUG_TAKEN = "ORGANIZATION_SLUG_TAKEN"
    IDENTITY_NUMBER_INVALID = "IDENTITY_NUMBER_INVALID"
    HTTP_ERROR = "HTTP_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class ErrorKind(StrEnum):
    """What sort of failure it is. The api layer turns it into an HTTP status."""

    VALIDATION = "validation"
    BUSINESS_RULE = "business_rule"
    NOT_FOUND = "not_found"
    CONFLICT = "conflict"
    FORBIDDEN = "forbidden"
    UNAUTHORIZED = "unauthorized"


class AppError(Exception):
    """Raise for every expected failure.

    params hold values the client shows in the message, never personal data.
    """

    def __init__(
        self,
        code: ErrorCode,
        kind: ErrorKind = ErrorKind.BUSINESS_RULE,
        params: Mapping[str, ErrorParam] | None = None,
    ) -> None:
        super().__init__(code.value)
        self.code = code
        self.kind = kind
        self.params: dict[str, ErrorParam] = dict(params or {})

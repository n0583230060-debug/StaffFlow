"""The base of every API model. The one place that turns snake_case into camelCase (6)."""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from app.domain.errors import ErrorParam


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
    )


class FieldError(ApiModel):
    field: str
    code: str


class ProblemDetails(ApiModel):
    """9.2: the body of every error answer."""

    status: int
    code: str
    params: dict[str, ErrorParam]
    errors: list[FieldError]

from typing import Any

from fastapi import APIRouter, FastAPI
from pydantic import TypeAdapter

from app.api.errors import add_error_handlers
from app.api.request_log import RequestLog
from app.api.schemas import ProblemDetails
from app.domain.permission import Permission
from app.infrastructure.logging import configure_logging

v1 = APIRouter(prefix="/api/v1")


@v1.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


class Server(FastAPI):
    def openapi(self) -> dict[str, Any]:  # Any: the type FastAPI gives the document
        """Adds the permission codes, so the generated client has them also when no route returns
        them."""
        document = super().openapi()
        schemas = document.setdefault("components", {}).setdefault("schemas", {})
        schemas.setdefault("Permission", TypeAdapter(Permission).json_schema())
        return document


def create_app() -> FastAPI:
    app = Server(
        title="gan-system",
        openapi_url="/api/v1/openapi.json",
        docs_url="/api/v1/docs",
        # every route may answer with ProblemDetails, so the generated client knows its shape
        responses={"default": {"model": ProblemDetails, "description": "ProblemDetails"}},
    )
    add_error_handlers(app)
    # added last, so it is the outermost and also sees the answer to an unexpected error
    app.add_middleware(RequestLog)
    app.include_router(v1)
    return app


configure_logging()
app = create_app()

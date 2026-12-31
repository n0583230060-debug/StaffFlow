from fastapi import APIRouter, FastAPI

from app.api.errors import add_error_handlers
from app.api.request_log import RequestLog
from app.api.schemas import ProblemDetails
from app.infrastructure.logging import configure_logging

v1 = APIRouter(prefix="/api/v1")


@v1.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def create_app() -> FastAPI:
    app = FastAPI(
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

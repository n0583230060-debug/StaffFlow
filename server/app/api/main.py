from fastapi import APIRouter, FastAPI

app = FastAPI(title="gan-system", openapi_url="/api/v1/openapi.json", docs_url="/api/v1/docs")

v1 = APIRouter(prefix="/api/v1")


@v1.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(v1)

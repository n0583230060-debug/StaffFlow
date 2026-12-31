# The server image, for api and worker. Build context is the project root.
FROM python:3.14-slim

COPY docker/certs/ /tmp/certs/
COPY docker/install-certs.sh /tmp/install-certs.sh
RUN sh /tmp/install-certs.sh && rm -rf /tmp/certs /tmp/install-certs.sh
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt

COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    UV_LINK_MODE=copy \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY server/pyproject.toml server/uv.lock server/.python-version ./
RUN uv sync --frozen --no-install-project
COPY server/ ./

EXPOSE 8000
CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]

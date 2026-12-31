"""10.3: which layer may import which. One table, read by test_layers.py."""

import ast
from dataclasses import dataclass
from pathlib import Path

LAYERS = ("domain", "application", "infrastructure", "api", "worker", "cli")

# the app layers each layer may import. api, worker and cli build the app, so they also wire
# in infrastructure. business logic stays in domain and application
ALLOWED: dict[str, set[str]] = {
    "domain": {"domain"},
    "application": {"domain", "application"},
    "infrastructure": {"domain", "application", "infrastructure"},
    "api": {"domain", "application", "infrastructure", "api"},
    "worker": {"domain", "application", "infrastructure", "worker"},
    "cli": {"domain", "application", "infrastructure", "cli"},
}

# outside packages a layer may not touch: no database or HTTP in domain, no SQLAlchemy or files in
# application
DB_AND_HTTP = {"sqlalchemy", "alembic", "psycopg", "fastapi", "starlette", "httpx", "uvicorn"}
FORBIDDEN_PACKAGES: dict[str, set[str]] = {
    "domain": DB_AND_HTTP | {"pydantic_settings", "openpyxl"},
    "application": DB_AND_HTTP | {"pydantic_settings", "openpyxl"},
}


@dataclass(frozen=True)
class Violation:
    file: str
    line: int
    layer: str
    imported: str

    def __str__(self) -> str:
        return f"{self.file}:{self.line} {self.layer} may not import {self.imported}"


def _imports(tree: ast.AST) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [(node.lineno, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            found.append((node.lineno, node.module))
    return found


def check(app_dir: Path) -> list[Violation]:
    """Every forbidden import under app_dir. Relative imports stay in their own package."""
    out: list[Violation] = []
    for layer in LAYERS:
        for file in sorted((app_dir / layer).rglob("*.py")):
            tree = ast.parse(file.read_text(encoding="utf-8"), filename=str(file))
            for line, name in _imports(tree):
                parts = name.split(".")
                if parts[0] == "app" and len(parts) > 1 and parts[1] in LAYERS:
                    bad = parts[1] not in ALLOWED[layer]
                else:
                    bad = parts[0] in FORBIDDEN_PACKAGES.get(layer, set())
                if bad:
                    rel = file.relative_to(app_dir).as_posix()
                    out.append(Violation(rel, line, layer, name))
    return out

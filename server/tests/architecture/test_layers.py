"""10.3: code of one layer may not use a layer that is forbidden to it."""

from pathlib import Path

import pytest

from tests.architecture.layers import LAYERS, check

APP = Path(__file__).resolve().parents[2] / "app"


def make_app(root: Path, files: dict[str, str]) -> Path:
    for layer in LAYERS:
        (root / layer).mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    return root


def test_the_server_code_keeps_the_layers() -> None:
    for layer in LAYERS:
        assert (APP / layer / "__init__.py").exists(), f"layer {layer} is missing"

    assert [str(v) for v in check(APP)] == []


@pytest.mark.parametrize(
    ("file", "text", "imported"),
    [
        ("domain/rule.py", "from app.infrastructure.db import base\n", "app.infrastructure.db"),
        ("domain/rule.py", "import sqlalchemy\n", "sqlalchemy"),
        ("domain/rule.py", "from fastapi import FastAPI\n", "fastapi"),
        ("domain/rule.py", "from app.application import clock\n", "app.application"),
        ("application/use.py", "from sqlalchemy.orm import Session\n", "sqlalchemy.orm"),
        ("application/use.py", "import app.api.main\n", "app.api.main"),
        ("infrastructure/repo.py", "from app.api import errors\n", "app.api"),
        ("api/routes.py", "from app.worker import main\n", "app.worker"),
        ("worker/jobs.py", "from app.api.main import app\n", "app.api.main"),
        ("cli/command.py", "from app.api.main import app\n", "app.api.main"),
        ("application/use.py", "from app.cli import dev_data\n", "app.cli"),
    ],
)
def test_a_forbidden_import_fails(tmp_path: Path, file: str, text: str, imported: str) -> None:
    app = make_app(tmp_path, {file: text})

    violations = check(app)

    assert [(v.file, v.imported) for v in violations] == [(file, imported)]


def test_an_allowed_import_passes(tmp_path: Path) -> None:
    app = make_app(
        tmp_path,
        {
            "domain/rule.py": "from datetime import date\nfrom app.domain import errors\n",
            "application/use.py": "from app.domain.errors import AppError\n",
            "infrastructure/repo.py": "import sqlalchemy\nfrom app.application import clock\n",
            "api/routes.py": "from fastapi import APIRouter\nfrom app.infrastructure import db\n",
        },
    )

    assert check(app) == []

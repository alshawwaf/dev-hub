"""Test setup: a throwaway SQLite file and generated secrets, set before any
backend module is imported (they read the environment at import time)."""
import os
import secrets
import sys
import tempfile
from pathlib import Path

import pytest

_tmp = tempfile.TemporaryDirectory(prefix="devhub-tests-", ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(_tmp.name) / "test.db").as_posix()
os.environ["SECRET_KEY"] = secrets.token_hex(32)
os.environ["SUPERADMIN_PASSWORD"] = secrets.token_hex(12)
os.environ["SUPERADMIN_EMAIL"] = "admin@lab.example.com"
os.environ["DOMAIN"] = "lab.example.com"
for _name in ("HUB_URL", "DEVHUB_MCP_TOKEN"):
    os.environ.pop(_name, None)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402  (creates the tables and seeds)


@pytest.fixture
def client():
    # https, so the client sends the Secure cookie back.
    return TestClient(main.app, base_url="https://hub.lab.example.com", follow_redirects=False)

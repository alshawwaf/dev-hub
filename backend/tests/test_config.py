"""The backend must not start without its required settings."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", ["SECRET_KEY", "SUPERADMIN_PASSWORD"])
@pytest.mark.parametrize("value", [None, "", "  "])
def test_refuses_to_start_without_required_setting(name, value, tmp_path):
    db_file = tmp_path / "never-created.db"
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{db_file.as_posix()}"}
    env.pop(name)
    if value is not None:
        env[name] = value
    result = subprocess.run([sys.executable, "-c", "import main"], cwd=BACKEND, env=env,
                            capture_output=True, text=True, timeout=120)
    assert result.returncode != 0
    assert f"{name} is not set" in result.stderr
    assert not db_file.exists()

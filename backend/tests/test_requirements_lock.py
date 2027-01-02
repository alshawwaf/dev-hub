"""The lock files: requirements.txt and requirements-dev.txt fix every package the image installs.

requirements.in lists what the backend uses directly. requirements.txt is made from it and names one
version and the checksums of every package, so two builds of the same commit install the same code.
These tests fail when a package is added to requirements.in and the lock file is not made again.
"""
import re
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
PIN = re.compile(r"^([A-Za-z0-9_.-]+)==([^\s\\;]+)")


def _name(raw):
    return re.sub(r"[-_.]+", "-", raw).lower()


def _direct(path):
    """Package names of an input file, with the version rule written there (or '')."""
    found = {}
    for line in (BACKEND / path).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        m = re.match(r"^([A-Za-z0-9_.-]+)(\[[^\]]*\])?(.*)$", line)
        found[_name(m.group(1))] = m.group(3).strip()
    return found


def _locked(path):
    """name -> list of (version, number of checksums) of a lock file."""
    found, current = {}, None
    for line in (BACKEND / path).read_text(encoding="utf-8").splitlines():
        m = PIN.match(line)
        if m:
            current = [m.group(2), 0]
            found.setdefault(_name(m.group(1)), []).append(current)
        elif current is not None and line.strip().startswith("--hash=sha256:"):
            current[1] += 1
    return found


def test_every_direct_package_is_locked():
    lock = _locked("requirements.txt")
    missing = sorted(set(_direct("requirements.in")) - set(lock))
    assert not missing, f"not in requirements.txt, make the lock file again: {missing}"


def test_every_locked_package_has_one_version_and_a_checksum():
    for path in ("requirements.txt", "requirements-dev.txt"):
        lock = _locked(path)
        assert lock, f"{path} names no package"
        for name, pins in lock.items():
            assert len(pins) == 1, f"{path}: {name} is locked to {len(pins)} versions"
            assert pins[0][1] > 0, f"{path}: {name} has no checksum"


def test_the_lock_follows_the_version_rules_of_the_input_file():
    lock = _locked("requirements.txt")
    rules = _direct("requirements.in")
    assert rules["bcrypt"] == "==3.1.7"
    assert lock["bcrypt"][0][0] == "3.1.7"
    # The code is written for SQLAlchemy 2.0; 2.1 changes the default PostgreSQL driver.
    assert lock["sqlalchemy"][0][0].startswith("2.0.")


def test_the_test_lock_holds_the_same_versions_plus_pytest():
    lock, dev = _locked("requirements.txt"), _locked("requirements-dev.txt")
    different = sorted(n for n in lock if dev.get(n, [[None]])[0][0] != lock[n][0][0])
    assert not different, f"requirements-dev.txt differs from requirements.txt: {different}"
    assert "pytest" in dev


def test_the_image_installs_from_the_lock_file_and_checks_the_checksums():
    dockerfile = (BACKEND / "Dockerfile").read_text(encoding="utf-8")
    assert "--require-hashes -r requirements.txt" in dockerfile

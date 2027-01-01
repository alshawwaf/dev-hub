"""The catalog seed adds what is missing and leaves existing rows alone."""
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

from db import models
from db.database import SessionLocal
from seed import seed

NEW_APPS = {
    "Narrated Video Builder": "narrated-video-builder",
    "Claude Code Agent": "claude-code-agent",
    "Gaia OS in SmartConsole": "gaia-os-in-smartconsole",
}


def test_new_pages_are_added_once_and_edits_survive():
    db = SessionLocal()
    try:
        rows = {a.name: a for a in db.query(models.Application).all()}
        for name, slug in NEW_APPS.items():
            assert rows[name].url == f"https://pages.lab.example.com/{slug}/"
            assert rows[name].embeddable and rows[name].is_live and not rows[name].proxy_embed
        total = len(rows)

        # An older install: one of them missing, another edited by an admin.
        db.delete(rows["Claude Code Agent"])
        edited = rows["Gaia OS in SmartConsole"]
        edited.description, edited.embeddable = "Edited", False
        db.commit()

        seed()
        seed()

        db.expire_all()
        names = [a.name for a in db.query(models.Application).all()]
        assert len(names) == len(set(names)) == total
        assert (edited.description, edited.embeddable) == ("Edited", False)
    finally:
        db.close()


def test_old_names_are_renamed_not_doubled_and_default_icons_move_on():
    db = SessionLocal()
    try:
        by_name = lambda name: db.query(models.Application).filter(models.Application.name == name).one()  # noqa: E731
        idp, pilot, bridge = by_name("Identity Provider (IdP)"), by_name("PolicyPilot"), by_name("Drawbridge")
        total = db.query(models.Application).count()

        # An older board: two former names, one earlier default icon, one icon an admin chose.
        idp.name, idp.icon = "IDP Simulator", "lucide:KeyRound"
        pilot.name, pilot.icon = "Policy Pilot", "https://lab.example.com/own.png"
        bridge.icon = "lucide:Cable"
        db.commit()

        seed()

        db.expire_all()
        names = [a.name for a in db.query(models.Application).all()]
        assert len(names) == len(set(names)) == total
        assert (idp.name, idp.icon) == ("Identity Provider (IdP)", "/logos/identity-provider.svg")
        assert (pilot.name, pilot.icon) == ("PolicyPilot", "https://lab.example.com/own.png")
        assert bridge.icon == "/logos/drawbridge.svg"
    finally:
        db.close()


def test_every_logo_of_the_catalog_is_a_file():
    logos = Path(__file__).resolve().parents[2] / "frontend" / "public" / "logos"
    db = SessionLocal()
    try:
        icons = [a.icon for a in db.query(models.Application).all() if a.icon and a.icon.startswith("/logos/")]
    finally:
        db.close()
    assert icons
    assert [i for i in icons if not (logos / i.removeprefix("/logos/")).is_file()] == []


def test_first_schema_is_migrated(tmp_path):
    """A database with only the first release's tables gets every later column."""
    db_file = tmp_path / "old.db"
    con = sqlite3.connect(db_file)
    con.executescript("""
        CREATE TABLE users (id INTEGER PRIMARY KEY, email VARCHAR NOT NULL UNIQUE,
            hashed_password VARCHAR NOT NULL, is_admin BOOLEAN, created_at DATETIME DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE applications (id INTEGER PRIMARY KEY, name VARCHAR NOT NULL, description TEXT, url VARCHAR,
            github_url VARCHAR, category VARCHAR, icon VARCHAR, is_live BOOLEAN,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME);
        INSERT INTO users (email, hashed_password, is_admin) VALUES ('admin@lab.example.com', 'kept', 1);
        INSERT INTO applications (name, url, is_live) VALUES ('My own app', 'https://own.lab.example.com', 1);
    """)
    con.close()
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{db_file.as_posix()}"}
    result = subprocess.run([sys.executable, "seed.py"], cwd=Path(__file__).resolve().parents[1],
                            env=env, capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stderr
    assert "ERROR" not in result.stdout
    con = sqlite3.connect(db_file)
    try:
        assert con.execute("SELECT hashed_password, is_admin, is_active FROM users").fetchall() == [("kept", 1, 1)]
        assert con.execute("SELECT url, placement FROM applications WHERE name='My own app'").fetchall() == \
            [("https://own.lab.example.com", "desktop")]
    finally:
        con.close()

"""The database address the backend hands to SQLAlchemy."""
from db.database import with_driver


def test_a_bare_postgres_address_gets_the_installed_driver():
    assert with_driver("postgresql://admin:pw@dev_hub_db:5432/dev_hub") == \
        "postgresql+psycopg2://admin:pw@dev_hub_db:5432/dev_hub"
    assert with_driver("postgres://admin:pw@db/dev_hub") == "postgresql+psycopg2://admin:pw@db/dev_hub"


def test_an_address_with_a_driver_is_kept():
    for url in ("postgresql+psycopg2://a:b@db/x", "postgresql+psycopg://a:b@db/x", "sqlite:////app/data/dev_hub.db"):
        assert with_driver(url) == url


def test_the_installed_driver_is_the_one_named():
    """requirements.txt and with_driver() must agree."""
    from pathlib import Path
    wanted = Path(__file__).resolve().parents[1].joinpath("requirements.txt").read_text(encoding="utf-8")
    assert "psycopg2-binary" in wanted

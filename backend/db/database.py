from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os



def with_driver(url: str) -> str:
    """Name the PostgreSQL driver that the image installs.

    A bare postgresql:// address means psycopg2 in SQLAlchemy 2.0 and psycopg 3 in
    SQLAlchemy 2.1. requirements.txt installs psycopg2, so with 2.1 the backend
    stopped at start with "No module named 'psycopg'". An address that already
    names a driver is left as it is.
    """
    for bare in ("postgresql://", "postgres://"):
        if url.startswith(bare):
            return "postgresql+psycopg2://" + url[len(bare):]
    return url


# Use SQLite stored in /app/data for persistence
SQLALCHEMY_DATABASE_URL = with_driver(os.getenv("DATABASE_URL", "sqlite:////app/data/dev_hub.db"))

if "sqlite" in SQLALCHEMY_DATABASE_URL:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
else:
    # Postgres (prod): never let a single statement, lock wait, or idle
    # transaction hang forever — that would tie up a pooled connection and,
    # once the pool and the request threadpool are starved, make *every*
    # request time out (the 504-on-everything failure mode). Hard timeouts
    # abort fast so the app self-heals; pre_ping drops dead connections.
    #
    # Pool sizing: max connections (pool_size + max_overflow = 40) is kept >=
    # the FastAPI/AnyIO sync threadpool (pinned to 40 in main.py). If the pool
    # were smaller than the threadpool, connection-holders and waiters can
    # circular-wait (a sync handler holds a connection while another blocks for
    # one) — that is exactly what parked 15 sessions idle-in-transaction. With
    # pool >= threadpool, every worker can always obtain a connection.
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        pool_pre_ping=True,
        pool_size=20,
        max_overflow=20,
        pool_recycle=1800,
        pool_timeout=15,
        connect_args={
            "connect_timeout": 10,
            "options": (
                "-c statement_timeout=8000"
                " -c lock_timeout=4000"
                " -c idle_in_transaction_session_timeout=15000"
            ),
        },
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

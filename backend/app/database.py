from collections.abc import Generator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

settings = get_settings()
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args)


@event.listens_for(engine, "connect")
def _sqlite_pragmas(dbapi_connection, _connection_record) -> None:
    if not settings.database_url.startswith("sqlite"):
        return
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.execute("PRAGMA temp_store=MEMORY")
    cursor.close()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _migrate_sqlite_columns() -> None:
    if not settings.database_url.startswith("sqlite"):
        return

    from sqlalchemy import inspect, text

    insp = inspect(engine)
    if "follower_results" not in insp.get_table_names():
        return

    existing = {c["name"] for c in insp.get_columns("follower_results")}
    follower_additions = [
        ("is_verified", "BOOLEAN DEFAULT 0 NOT NULL"),
        ("is_private", "BOOLEAN DEFAULT 0 NOT NULL"),
        ("business_category", "VARCHAR(256)"),
    ]
    with engine.begin() as conn:
        for name, ddl in follower_additions:
            if name not in existing:
                conn.execute(text(f"ALTER TABLE follower_results ADD COLUMN {name} {ddl}"))

def init_db() -> None:
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _migrate_sqlite_columns()

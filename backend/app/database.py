import os
from collections.abc import Iterator
from functools import lru_cache

from fastapi import HTTPException
from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session


def database_url() -> str | URL:
    if os.getenv("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    password = os.environ.get("DB_PASSWORD")
    if not password:
        raise RuntimeError("DB_PASSWORD is required")
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("DB_USER", "smartcart"),
        password=password,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "smartcart"),
    )


@lru_cache
def get_engine() -> Engine:
    return create_engine(
        database_url(), pool_pre_ping=True, connect_args={"connect_timeout": 3}
    )


def get_session() -> Iterator[Session]:
    try:
        engine = get_engine()
    except (RuntimeError, ValueError):
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    with Session(engine) as session:
        yield session

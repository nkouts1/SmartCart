"""Local-only SmartCart service foundation. No external data collection."""
import logging
import os
from functools import lru_cache

from fastapi import FastAPI, HTTPException
from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)
app = FastAPI(title="SmartCart API", version="0.1.0")


@lru_cache
def get_engine() -> Engine:
    password = os.environ.get("DB_PASSWORD")
    if not password:
        raise RuntimeError("DB_PASSWORD is required")
    return create_engine(
        URL.create("postgresql+psycopg", username="smartcart", password=password,
                   host=os.environ.get("DB_HOST", "localhost"), database="smartcart"),
        pool_pre_ping=True, connect_args={"connect_timeout": 3},
    )


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readyz")
def ready() -> dict[str, str]:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except (SQLAlchemyError, RuntimeError):
        logger.warning("Database readiness check failed")
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    return {"status": "ready"}


@app.get("/api/v1/status")
def status() -> dict[str, str | bool]:
    return {"name": "SmartCart", "phase": "foundation", "live_data": False}

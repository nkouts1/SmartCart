import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.catalog import router
from app.database import get_engine
from app.models import SCHEMA_REVISION

logger = logging.getLogger(__name__)
app = FastAPI(title="SmartCart API", version="0.2.0")
app.include_router(router)


@app.exception_handler(SQLAlchemyError)
def database_error(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    logger.warning("Database request failed")
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readyz")
def ready() -> dict[str, str]:
    try:
        with get_engine().connect() as connection:
            revision = connection.execute(
                text("SELECT version_num FROM alembic_version")
            ).scalar_one()
            if revision != SCHEMA_REVISION:
                raise RuntimeError("Database migration required")
    except (SQLAlchemyError, RuntimeError, ValueError):
        logger.warning("Database readiness check failed")
        raise HTTPException(status_code=503, detail="Database unavailable") from None
    return {"status": "ready"}


@app.get("/api/v1/status")
def status() -> dict[str, str | bool]:
    return {"name": "SmartCart", "phase": "synthetic_catalog", "live_data": False}

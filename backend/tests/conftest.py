import os
import uuid
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from app.database import get_session
from app.main import app
from app.seed import seed
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session


@pytest.fixture
def schema_engine():
    url = os.getenv("SMARTCART_TEST_DATABASE_URL")
    if not url:
        pytest.skip(
            "SMARTCART_TEST_DATABASE_URL is required for PostgreSQL integration tests"
        )
    schema = "test_" + uuid.uuid4().hex
    admin = create_engine(url)
    with admin.begin() as connection:
        connection.execute(text(f"CREATE SCHEMA {schema}"))
    engine = create_engine(url, connect_args={"options": f"-csearch_path={schema}"})
    try:
        yield engine
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(text(f"DROP SCHEMA {schema} CASCADE"))
        admin.dispose()


def migrate(engine):
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")


@pytest.fixture
def catalog_engine(schema_engine):
    migrate(schema_engine)
    seed(schema_engine)
    return schema_engine


@pytest.fixture
def api(catalog_engine):
    def session():
        with Session(catalog_engine) as value:
            yield value

    app.dependency_overrides[get_session] = session
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()

from unittest.mock import MagicMock, patch

from app.main import app
from app.models import SCHEMA_REVISION
from app.search import normalize_search
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

client = TestClient(app)


def test_liveness_does_not_require_database():
    assert client.get("/healthz").json() == {"status": "ok"}


def test_readiness_checks_schema_revision():
    engine = MagicMock()
    engine.connect.return_value.__enter__.return_value.execute.return_value.scalar_one.return_value = SCHEMA_REVISION
    with patch("app.main.get_engine", return_value=engine):
        assert client.get("/readyz").status_code == 200


def test_readiness_rejects_wrong_revision():
    engine = MagicMock()
    engine.connect.return_value.__enter__.return_value.execute.return_value.scalar_one.return_value = "old"
    with patch("app.main.get_engine", return_value=engine):
        assert client.get("/readyz").status_code == 503


def test_readiness_failure_does_not_leak_connection_details():
    with patch(
        "app.main.get_engine", side_effect=OperationalError("secret", {}, Exception())
    ):
        response = client.get("/readyz")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


def test_live_data_is_explicitly_disabled():
    assert client.get("/api/v1/status").json()["live_data"] is False


def test_normalize_greek_accents_and_final_sigma():
    assert normalize_search("  ΓΑΛΑ ΠΛΗΡΕΣ ") == normalize_search("γάλα πλήρες")


def test_invalid_pagination_is_rejected_without_database():
    from app.database import get_session

    app.dependency_overrides[get_session] = lambda: None
    try:
        for query in ("page=0", "page=10001", "page_size=101", "q=" + "x" * 101):
            assert client.get("/api/v1/products?" + query).status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_missing_database_configuration_is_sanitized():
    with patch(
        "app.database.get_engine", side_effect=RuntimeError("secret configuration")
    ):
        response = client.get("/api/v1/products")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}

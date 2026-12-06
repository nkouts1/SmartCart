from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.main import app

client = TestClient(app)


def test_liveness_does_not_require_database():
    assert client.get("/healthz").json() == {"status": "ok"}


def test_readiness_checks_database():
    engine = MagicMock()
    with patch("app.main.get_engine", return_value=engine):
        assert client.get("/readyz").status_code == 200
    engine.connect.return_value.__enter__.return_value.execute.assert_called_once()


def test_readiness_failure_does_not_leak_connection_details():
    with patch("app.main.get_engine", side_effect=OperationalError("secret", {}, Exception())):
        response = client.get("/readyz")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


def test_live_data_is_explicitly_disabled():
    assert client.get("/api/v1/status").json()["live_data"] is False

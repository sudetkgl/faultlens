from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from app.core.config import settings

HEALTH_URL = f"{settings.API_V1_PREFIX}/health"


def test_health_status_code(client: TestClient) -> None:
    response = client.get(HEALTH_URL)

    assert response.status_code == 200


def test_health_response_status(client: TestClient) -> None:
    response = client.get(HEALTH_URL)

    assert response.json()["status"] == "healthy"


def test_health_service_metadata(client: TestClient) -> None:
    data = client.get(HEALTH_URL).json()

    assert data["service"] == settings.APP_NAME
    assert data["version"] == settings.APP_VERSION
    assert data["environment"] == settings.ENVIRONMENT


def test_health_response_schema(client: TestClient) -> None:
    data = client.get(HEALTH_URL).json()

    expected_fields = {
        "status",
        "service",
        "version",
        "environment",
        "timestamp",
        "uptime_seconds",
    }

    assert set(data.keys()) == expected_fields


def test_health_timestamp(client: TestClient) -> None:
    data = client.get(HEALTH_URL).json()

    timestamp = datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))

    assert timestamp.utcoffset() == timedelta(0)


def test_health_uptime(client: TestClient) -> None:
    data = client.get(HEALTH_URL).json()

    assert isinstance(data["uptime_seconds"], (int, float))
    assert data["uptime_seconds"] >= 0


def test_health_content_type(client: TestClient) -> None:
    response = client.get(HEALTH_URL)

    assert response.headers["content-type"].startswith("application/json")


def test_health_invalid_method(client: TestClient) -> None:
    response = client.post(HEALTH_URL)

    assert response.status_code == 405


def test_nonexistent_endpoint(client: TestClient) -> None:
    response = client.get("/nonexistent-endpoint")

    assert response.status_code == 404


def test_openapi_schema(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert HEALTH_URL in response.json()["paths"]

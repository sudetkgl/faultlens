from uuid import UUID

import pytest
from fastapi.testclient import TestClient


def test_health_check(user_client: TestClient) -> None:
    response = user_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "user-service"


def test_list_users(user_client: TestClient) -> None:
    response = user_client.get("/api/v1/users")

    assert response.status_code == 200
    assert len(response.json()) == 4


@pytest.mark.parametrize(
    ("user_id", "expected_status"),
    [
        (1, "active"),
        (2, "active"),
        (3, "inactive"),
        (4, "suspended"),
    ],
)
def test_get_existing_user(
    user_client: TestClient,
    user_id: int,
    expected_status: str,
) -> None:
    response = user_client.get(f"/api/v1/users/{user_id}")

    assert response.status_code == 200
    assert response.json()["id"] == user_id
    assert response.json()["status"] == expected_status


def test_user_not_found(user_client: TestClient) -> None:
    response = user_client.get("/api/v1/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.parametrize("user_id", [0, -1, "abc"])
def test_invalid_user_id(
    user_client: TestClient,
    user_id: int | str,
) -> None:
    response = user_client.get(f"/api/v1/users/{user_id}")

    assert response.status_code == 422


def test_correlation_id_preserved(
    user_client: TestClient,
) -> None:
    correlation_id = "faultlens-test-user-001"

    response = user_client.get(
        "/api/v1/users/1",
        headers={"X-Correlation-ID": correlation_id},
    )

    assert response.status_code == 200
    assert response.headers["X-Correlation-ID"] == correlation_id


def test_request_id_generated(
    user_client: TestClient,
) -> None:
    response = user_client.get("/health")

    request_id = response.headers["X-Request-ID"]

    assert str(UUID(request_id)) == request_id


def test_response_time_header(
    user_client: TestClient,
) -> None:
    response = user_client.get("/health")

    duration = float(response.headers["X-Response-Time-MS"])

    assert duration >= 0

from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient

from microservices.user_service import main as user_main
from microservices.user_service.repository import UserRepository


@pytest.fixture
def integrated_order_client(
    monkeypatch: pytest.MonkeyPatch,
    order_client: TestClient,
) -> Iterator[TestClient]:
    original_client = httpx.AsyncClient

    monkeypatch.setattr(
        user_main,
        "repository",
        UserRepository(),
    )

    def create_client(*args, **kwargs):
        kwargs["transport"] = httpx.ASGITransport(
            app=user_main.app,
        )

        return original_client(*args, **kwargs)

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        create_client,
    )

    yield order_client


@pytest.mark.parametrize("user_id", [1, 2])
def test_active_user_can_create_order(
    integrated_order_client: TestClient,
    valid_order: dict,
    user_id: int,
) -> None:
    valid_order["user_id"] = user_id

    response = integrated_order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 201
    assert response.json()["user_id"] == user_id
    assert response.json()["status"] == "pending"
    assert response.json()["total_price"] == "179.98"


@pytest.mark.parametrize("user_id", [3, 4])
def test_inactive_user_cannot_create_order(
    integrated_order_client: TestClient,
    valid_order: dict,
    user_id: int,
) -> None:
    valid_order["user_id"] = user_id

    response = integrated_order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == ("User account is not active")


def test_nonexistent_user_cannot_create_order(
    integrated_order_client: TestClient,
    valid_order: dict,
) -> None:
    valid_order["user_id"] = 999

    response = integrated_order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_rejected_orders_are_not_persisted(
    integrated_order_client: TestClient,
    valid_order: dict,
) -> None:
    for user_id in [3, 4, 999]:
        valid_order["user_id"] = user_id

        response = integrated_order_client.post(
            "/api/v1/orders",
            json=valid_order,
        )

        assert response.status_code in (403, 404)

    response = integrated_order_client.get(
        "/api/v1/orders",
    )

    assert response.status_code == 200
    assert response.json() == []


def test_complete_order_lifecycle(
    integrated_order_client: TestClient,
    valid_order: dict,
) -> None:
    created = integrated_order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert created.status_code == 201

    order = created.json()
    order_id = order["id"]

    retrieved = integrated_order_client.get(
        f"/api/v1/orders/{order_id}",
    )

    assert retrieved.status_code == 200
    assert retrieved.json() == order

    orders = integrated_order_client.get(
        "/api/v1/orders",
    )

    assert orders.status_code == 200
    assert len(orders.json()) == 1
    assert orders.json()[0] == order


def test_correlation_id_across_services(
    integrated_order_client: TestClient,
    valid_order: dict,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    correlation_id = "faultlens-integration-001"
    captured_ids: list[str] = []

    original_handle_request = httpx.ASGITransport.handle_async_request

    async def capture_request(self, request):
        captured_ids.append(request.headers["X-Correlation-ID"])

        response = await original_handle_request(
            self,
            request,
        )

        assert response.headers["X-Correlation-ID"] == (correlation_id)

        return response

    monkeypatch.setattr(
        httpx.ASGITransport,
        "handle_async_request",
        capture_request,
    )

    response = integrated_order_client.post(
        "/api/v1/orders",
        json=valid_order,
        headers={"X-Correlation-ID": correlation_id},
    )

    assert response.status_code == 201
    assert response.headers["X-Correlation-ID"] == (correlation_id)
    assert captured_ids == [correlation_id]

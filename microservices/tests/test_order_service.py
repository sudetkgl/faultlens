from collections.abc import Callable
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def mock_user_service(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable:
    original_client = httpx.AsyncClient

    def configure(handler: Callable) -> None:
        transport = httpx.MockTransport(handler)

        def create_client(*args, **kwargs):
            kwargs["transport"] = transport
            return original_client(*args, **kwargs)

        monkeypatch.setattr(
            httpx,
            "AsyncClient",
            create_client,
        )

    return configure


def active_user_response(
    request: httpx.Request,
) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "id": 1,
            "username": "alex",
            "email": "alex@example.com",
            "status": "active",
        },
    )


def test_health_check(order_client: TestClient) -> None:
    response = order_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "order-service"


def test_empty_order_list(order_client: TestClient) -> None:
    response = order_client.get("/api/v1/orders")

    assert response.status_code == 200
    assert response.json() == []


def test_create_order(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    mock_user_service(active_user_response)

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["user_id"] == 1
    assert data["quantity"] == 2
    assert data["unit_price"] == "89.99"
    assert data["total_price"] == "179.98"
    assert data["status"] == "pending"
    assert "id" in data
    assert "created_at" in data


def test_get_created_order(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    mock_user_service(active_user_response)

    created = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert created.status_code == 201

    order_id = created.json()["id"]

    response = order_client.get(
        f"/api/v1/orders/{order_id}",
    )

    assert response.status_code == 200
    assert response.json() == created.json()


def test_list_created_orders(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    mock_user_service(active_user_response)

    created = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert created.status_code == 201

    response = order_client.get("/api/v1/orders")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0] == created.json()


def test_order_not_found(
    order_client: TestClient,
) -> None:
    response = order_client.get(
        f"/api/v1/orders/{uuid4()}",
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Order not found"


def test_invalid_order_id(
    order_client: TestClient,
) -> None:
    response = order_client.get(
        "/api/v1/orders/invalid-id",
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("user_id", 0),
        ("product_name", ""),
        ("quantity", 0),
        ("quantity", 101),
        ("unit_price", "0"),
        ("unit_price", "-10"),
        ("unit_price", "10.999"),
    ],
)
def test_invalid_order_data(
    order_client: TestClient,
    valid_order: dict,
    field: str,
    value: object,
) -> None:
    valid_order[field] = value

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "status",
    ["inactive", "suspended"],
)
def test_inactive_user(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
    status: str,
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "id": 1,
                "username": "alex",
                "email": "alex@example.com",
                "status": status,
            },
        )

    mock_user_service(handler)

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == ("User account is not active")


def test_user_not_found(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    mock_user_service(lambda request: httpx.Response(404))

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_user_service_unavailable(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(
            "Connection refused",
            request=request,
        )

    mock_user_service(handler)

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 503
    assert response.json()["detail"] == ("User Service unavailable")


def test_user_service_timeout(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout(
            "Request timed out",
            request=request,
        )

    mock_user_service(handler)

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 504
    assert response.json()["detail"] == "User Service timeout"


def test_unexpected_user_service_response(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    mock_user_service(lambda request: httpx.Response(500))

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 502
    assert response.json()["detail"] == ("Invalid User Service response")


def test_invalid_user_service_data(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    mock_user_service(
        lambda request: httpx.Response(
            200,
            json={"unexpected": "data"},
        )
    )

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 502
    assert response.json()["detail"] == ("Invalid User Service data")


def test_failed_order_not_persisted(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    mock_user_service(lambda request: httpx.Response(404))

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
    )

    assert response.status_code == 404

    orders = order_client.get("/api/v1/orders")

    assert orders.status_code == 200
    assert orders.json() == []


def test_correlation_id_propagation(
    order_client: TestClient,
    valid_order: dict,
    mock_user_service: Callable,
) -> None:
    correlation_id = "faultlens-test-order-001"

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["X-Correlation-ID"] == (correlation_id)
        assert request.url.path == "/api/v1/users/1"

        return active_user_response(request)

    mock_user_service(handler)

    response = order_client.post(
        "/api/v1/orders",
        json=valid_order,
        headers={"X-Correlation-ID": correlation_id},
    )

    assert response.status_code == 201
    assert response.headers["X-Correlation-ID"] == (correlation_id)

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from microservices.order_service import main as order_main
from microservices.order_service.repository import OrderRepository
from microservices.user_service import main as user_main
from microservices.user_service.repository import UserRepository


@pytest.fixture
def user_client(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[TestClient]:
    monkeypatch.setattr(
        user_main,
        "repository",
        UserRepository(),
    )

    with TestClient(user_main.app) as client:
        yield client


@pytest.fixture
def order_client(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[TestClient]:
    monkeypatch.setattr(
        order_main,
        "repository",
        OrderRepository(),
    )

    with TestClient(order_main.app) as client:
        yield client


@pytest.fixture
def valid_order() -> dict:
    return {
        "user_id": 1,
        "product_name": "Mechanical Keyboard",
        "quantity": 2,
        "unit_price": "89.99",
    }

"""In-memory order repository."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

from microservices.order_service.schemas import (
    OrderCreate,
    OrderResponse,
    OrderStatus,
)


class OrderRepository:
    def __init__(self) -> None:
        self._orders: dict[UUID, OrderResponse] = {}

    def create(
        self,
        data: OrderCreate,
    ) -> OrderResponse:
        order = OrderResponse(
            id=uuid4(),
            user_id=data.user_id,
            product_name=data.product_name,
            quantity=data.quantity,
            unit_price=data.unit_price,
            total_price=data.unit_price * data.quantity,
            status=OrderStatus.PENDING,
            created_at=datetime.now(UTC),
        )

        self._orders[order.id] = order
        return order

    def get_all(self) -> list[OrderResponse]:
        return list(self._orders.values())

    def get_by_id(
        self,
        order_id: UUID,
    ) -> OrderResponse | None:
        return self._orders.get(order_id)

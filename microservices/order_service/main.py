"""FaultLens demo Order Service."""

import os
from uuid import UUID

from fastapi import FastAPI, HTTPException, Request

from microservices.common.config import ServiceConfig
from microservices.common.logging import setup_logging
from microservices.common.middleware import (
    register_request_middleware,
)
from microservices.order_service.client import UserServiceClient
from microservices.order_service.repository import OrderRepository
from microservices.order_service.schemas import (
    HealthResponse,
    OrderCreate,
    OrderResponse,
)

config = ServiceConfig.from_env(
    service_name="order-service",
    default_port=8002,
)

logger = setup_logging(
    config.service_name,
    config.log_level,
)

repository = OrderRepository()

user_client = UserServiceClient(
    base_url=os.getenv(
        "USER_SERVICE_URL",
        "http://127.0.0.1:8001",
    ),
    timeout=config.request_timeout,
    logger=logger,
)

app = FastAPI(
    title="FaultLens Order Service",
    description="Demo order management microservice.",
    version=config.version,
)

register_request_middleware(app, logger)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service=config.service_name,
        version=config.version,
        environment=config.environment,
    )


@app.post(
    "/api/v1/orders",
    response_model=OrderResponse,
    status_code=201,
)
async def create_order(
    data: OrderCreate,
    request: Request,
) -> OrderResponse:
    await user_client.validate_user(
        user_id=data.user_id,
        correlation_id=request.state.correlation_id,
    )

    return repository.create(data)


@app.get(
    "/api/v1/orders",
    response_model=list[OrderResponse],
)
async def get_orders() -> list[OrderResponse]:
    return repository.get_all()


@app.get(
    "/api/v1/orders/{order_id}",
    response_model=OrderResponse,
)
async def get_order(order_id: UUID) -> OrderResponse:
    order = repository.get_by_id(order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    return order

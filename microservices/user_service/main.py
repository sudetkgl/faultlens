"""FaultLens demo User Service."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from microservices.common.config import ServiceConfig
from microservices.common.logging import setup_logging
from microservices.common.middleware import (
    register_request_middleware,
)
from microservices.user_service.repository import UserRepository
from microservices.user_service.schemas import (
    HealthResponse,
    UserResponse,
)

config = ServiceConfig.from_env(
    service_name="user-service",
    default_port=8001,
)

logger = setup_logging(
    config.service_name,
    config.log_level,
)

repository = UserRepository()

app = FastAPI(
    title="FaultLens User Service",
    description="Demo user management microservice.",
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


@app.get("/api/v1/users", response_model=list[UserResponse])
async def get_users() -> list[UserResponse]:
    return repository.get_all()


@app.get(
    "/api/v1/users/{user_id}",
    response_model=UserResponse,
)
async def get_user(
    user_id: Annotated[int, Path(gt=0)],
) -> UserResponse:
    user = repository.get_by_id(user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return user

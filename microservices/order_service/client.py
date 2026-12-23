"""HTTP client for communication with the User Service."""

import logging

import httpx
from fastapi import HTTPException
from pydantic import ValidationError

from microservices.user_service.schemas import (
    UserResponse,
    UserStatus,
)


class UserServiceClient:
    def __init__(
        self,
        base_url: str,
        timeout: float,
        logger: logging.Logger,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logger

    async def validate_user(
        self,
        user_id: int,
        correlation_id: str,
    ) -> UserResponse:
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
            ) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/users/{user_id}",
                    headers={
                        "X-Correlation-ID": correlation_id,
                    },
                )

        except httpx.TimeoutException as exc:
            self.logger.error(
                "User Service request timed out",
                extra={"correlation_id": correlation_id},
            )

            raise HTTPException(
                status_code=504,
                detail="User Service timeout",
            ) from exc

        except httpx.RequestError as exc:
            self.logger.error(
                "User Service is unavailable",
                extra={"correlation_id": correlation_id},
            )

            raise HTTPException(
                status_code=503,
                detail="User Service unavailable",
            ) from exc

        if response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        if response.status_code != 200:
            self.logger.error(
                "Unexpected User Service response",
                extra={
                    "correlation_id": correlation_id,
                    "status_code": response.status_code,
                },
            )

            raise HTTPException(
                status_code=502,
                detail="Invalid User Service response",
            )

        try:
            user = UserResponse.model_validate(response.json())

        except (ValueError, ValidationError) as exc:
            raise HTTPException(
                status_code=502,
                detail="Invalid User Service data",
            ) from exc

        if user.status != UserStatus.ACTIVE:
            raise HTTPException(
                status_code=403,
                detail="User account is not active",
            )

        return user

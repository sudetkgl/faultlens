"""Request tracking middleware for FaultLens microservices."""

import logging
import re
import time
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from starlette.middleware.base import RequestResponseEndpoint


def resolve_correlation_id(value: str | None) -> str:
    if value and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value):
        return value

    return str(uuid4())


def register_request_middleware(
    app: FastAPI,
    logger: logging.Logger,
) -> None:
    @app.middleware("http")
    async def track_request(
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        request_id = str(uuid4())

        correlation_id = resolve_correlation_id(request.headers.get("X-Correlation-ID"))

        request.state.request_id = request_id
        request.state.correlation_id = correlation_id

        start_time = time.perf_counter()

        log_context = {
            "request_id": request_id,
            "correlation_id": correlation_id,
            "method": request.method,
            "path": request.url.path,
        }

        try:
            response = await call_next(request)

        except Exception:
            duration_ms = round(
                (time.perf_counter() - start_time) * 1000,
                3,
            )

            logger.exception(
                "Request failed",
                extra={
                    **log_context,
                    "status_code": 500,
                    "duration_ms": duration_ms,
                },
            )
            raise

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            3,
        )

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Correlation-ID"] = correlation_id
        response.headers["X-Response-Time-Ms"] = str(duration_ms)

        if response.status_code >= 500:
            log_level = logging.ERROR
        elif response.status_code >= 400:
            log_level = logging.WARNING
        else:
            log_level = logging.INFO

        logger.log(
            log_level,
            "Request completed",
            extra={
                **log_context,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )

        return response

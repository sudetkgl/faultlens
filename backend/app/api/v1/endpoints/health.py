from datetime import UTC, datetime
from time import monotonic

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthResponse

router = APIRouter(tags=["Health"])

START_TIME = monotonic()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check application health",
    description="Returns the current application health status.",
)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(UTC),
        uptime_seconds=round(monotonic() - START_TIME, 2),
    )

"""Data schemas for the User Service."""

from enum import StrEnum

from pydantic import BaseModel, Field


class UserStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class UserResponse(BaseModel):
    id: int = Field(gt=0)
    username: str
    email: str
    status: UserStatus


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str

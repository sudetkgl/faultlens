"""Data schemas for the Order Service."""

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field


class OrderStatus(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class OrderCreate(BaseModel):
    user_id: int = Field(gt=0)
    product_name: str = Field(min_length=1, max_length=100)
    quantity: int = Field(gt=0, le=100)
    unit_price: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
    )


class OrderResponse(BaseModel):
    id: UUID
    user_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    status: OrderStatus
    created_at: datetime


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str

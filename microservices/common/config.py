"""Shared configuration for FaultLens demo microservices."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str
    port: int
    version: str = "0.1.0"
    environment: str = "development"
    log_level: str = "INFO"
    request_timeout: float = 5.0

    @classmethod
    def from_env(
        cls,
        service_name: str,
        default_port: int,
    ) -> "ServiceConfig":
        return cls(
            service_name=os.getenv("SERVICE_NAME", service_name),
            port=int(os.getenv("SERVICE_PORT", str(default_port))),
            version=os.getenv("SERVICE_VERSION", "0.1.0"),
            environment=os.getenv("ENVIRONMENT", "development"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            request_timeout=float(os.getenv("REQUEST_TIMEOUT", "5.0")),
        )

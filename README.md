
# FaultLens

### AI-Powered Incident Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Framework-009688)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![Tests](https://img.shields.io/badge/Tests-54%20Passed-brightgreen)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

## Overview

FaultLens is an incident intelligence platform designed to
simulate, observe, and eventually analyze failures in
distributed software systems.

The project aims to combine microservice architecture,
structured logging, observability, failure simulation,
and artificial intelligence to support automated root
cause analysis.

Rather than building a conventional e-commerce application,
FaultLens uses interconnected business services as a
controlled environment for studying distributed system
failures and recovery behavior.

## Project Objectives

- Simulate realistic microservice failures.
- Track requests across distributed services.
- Collect structured operational data.
- Detect service disruptions and abnormal behavior.
- Develop AI-assisted root cause analysis.
- Improve incident investigation and recovery workflows.

## System Architecture

```mermaid
flowchart TD
    C[Client]

    C --> B[FaultLens Backend :8000]
    C --> O[Order Service :8002]
    C --> U[User Service :8001]

    O -->|HTTP / Correlation ID| U

    U --> UR[User Repository]
    O --> OR[Order Repository]

    B --> L[Structured Logs]
    U --> L
    O --> L

    L -.-> OBS[Planned Observability Layer]
    OBS -.-> AI[Planned AI Analysis Engine]
    AI -.-> D[Planned Incident Dashboard]
```

Solid connections represent implemented components.
Dashed connections represent planned functionality.

## Implemented Features

### Core Backend

- FastAPI-based REST API
- Modular backend architecture
- Application configuration management
- Health monitoring endpoint
- Environment-based configuration
- OpenAPI documentation

### Microservices

#### User Service

- User retrieval and listing
- Account status management through predefined user data
- Active, inactive, and suspended account states
- Input validation
- Health monitoring

#### Order Service

- Order creation and retrieval
- User Service integration
- User account validation
- Decimal-based price calculations
- Upstream error handling
- Request timeout handling
- Health monitoring

Repositories currently use in-memory storage.

### Request Tracking

- Unique request identifiers
- Cross-service correlation identifiers
- Structured JSON logging
- HTTP status tracking
- Request duration measurement

Correlation IDs allow related events to be identified
across multiple services.

### Failure Simulation

FaultLens currently supports controlled service outage
and recovery scenarios.

| Scenario | Expected Response |
|---|---|
| Successful order creation | HTTP 201 |
| Invalid request data | HTTP 422 |
| Inactive user | HTTP 403 |
| User not found | HTTP 404 |
| Invalid upstream response | HTTP 502 |
| User Service unavailable | HTTP 503 |
| Upstream request timeout | HTTP 504 |
| Service recovery | HTTP 201 |

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python 3.12 |
| API Framework | FastAPI |
| Data Validation | Pydantic |
| HTTP Communication | HTTPX |
| ASGI Server | Uvicorn |
| Containerization | Docker |
| Container Orchestration | Docker Compose |
| Automated Testing | Pytest |
| Code Quality | Ruff |
| Continuous Integration | GitHub Actions |
| Version Control | Git and GitHub |

## Docker Infrastructure

The system consists of three independently running
containers connected through a dedicated Docker network.

| Service | Port | Memory Limit | CPU Limit |
|---|---:|---:|---:|
| Backend | 8000 | 512 MB | 1.0 |
| User Service | 8001 | 256 MB | 0.5 |
| Order Service | 8002 | 256 MB | 0.5 |

The User Service and Order Service share a common
microservices Docker image.

### Container Security

- Multi-stage Docker builds
- Non-root container execution
- Read-only root filesystems
- Dropped Linux capabilities
- No-new-privileges security policy
- Temporary writable storage
- CPU and memory restrictions
- Process count restrictions
- Localhost-only port exposure
- Container health checks
- Log rotation
- Exclusion of test files from runtime images

## Getting Started

### Prerequisites

- Git
- Docker
- Docker Compose v2

### Clone the Repository

```bash
git clone https://github.com/sudetkgl/faultlens.git
cd faultlens
```

### Build and Start Services

```bash
docker compose build
docker compose up -d --wait --wait-timeout 120
```

### Verify Container Status

```bash
docker compose ps
```

### Stop Services

```bash
docker compose down --remove-orphans
```

## API Documentation

Interactive API documentation is available at:

- Backend: http://localhost:8000/docs
- User Service: http://localhost:8001/docs
- Order Service: http://localhost:8002/docs

### API Endpoints

| Service | Method | Endpoint |
|---|---|---|
| Backend | GET | `/api/v1/health` |
| User Service | GET | `/health` |
| User Service | GET | `/api/v1/users` |
| User Service | GET | `/api/v1/users/{user_id}` |
| Order Service | GET | `/health` |
| Order Service | GET | `/api/v1/orders` |
| Order Service | POST | `/api/v1/orders` |
| Order Service | GET | `/api/v1/orders/{order_id}` |

### Example: Create an Order

```bash
curl -X POST http://localhost:8002/api/v1/orders \
  -H "Content-Type: application/json" \
  -H "X-Correlation-ID: faultlens-demo-001" \
  -d '{
    "user_id": 1,
    "product_name": "Mechanical Keyboard",
    "quantity": 2,
    "unit_price": "89.99"
  }'
```

Expected response: HTTP 201 Created.

### Trace a Request Across Services

```bash
docker compose logs --no-color user-service order-service \
  | grep -F "faultlens-demo-001"
```

## Failure and Recovery Demonstration

Stop the User Service:

```bash
docker compose stop user-service
```

Repeat the order creation request.

Expected response:

```json
{
  "detail": "User Service unavailable"
}
```

HTTP status: 503 Service Unavailable.

Restore the service:

```bash
docker compose start user-service
docker compose up -d --wait --wait-timeout 120
```

Repeat the request to verify successful recovery.

The Order Service health endpoint represents service
liveness and does not guarantee upstream availability.

## Automated Testing

The project currently contains 54 automated tests.

| Test Suite | Passed |
|---|---:|
| Backend | 10 |
| User Service | 13 |
| Order Service | 23 |
| Service Integration | 8 |
| **Total** | **54** |

All 54 tests passed in the latest verified local test run.

Test coverage includes:

- API behavior
- Request validation
- Business logic
- Upstream service failures
- Request timeouts
- Invalid upstream responses
- Cross-service correlation ID propagation
- In-process service integration
- Rejected order persistence prevention

### Run Tests Locally

```bash
python -m venv .venv
source .venv/bin/activate

python -m pip install \
  -r backend/requirements.txt \
  -r microservices/requirements.txt

python -m pytest
```

### Code Quality

```bash
python -m ruff check backend microservices
python -m ruff format --check backend microservices
```

## Continuous Integration

GitHub Actions workflows are configured for:

### Python CI

- Dependency installation
- Dependency compatibility checks
- Ruff linting
- Code formatting validation
- Automated testing

### Docker CI

- Docker Compose validation
- Docker image builds
- Container health verification
- Container security checks
- Service communication testing
- Correlation ID verification
- Automated outage simulation
- Service recovery validation
- Resource usage reporting
- Container cleanup

## Initial Infrastructure Measurements

| Metric | Observed Value |
|---|---:|
| Backend image size | 213 MB |
| Shared microservices image size | 149 MB |
| Automated tests | 54 |
| Latest local test duration | 0.57 seconds |

These measurements are initial development references,
not production performance benchmarks.

## Development Roadmap

- [x] Core backend architecture
- [x] REST API infrastructure
- [x] Docker infrastructure
- [x] Container security
- [x] Microservice architecture
- [x] Inter-service communication
- [x] Structured logging
- [x] Correlation ID tracking
- [x] Failure and recovery simulation
- [x] Automated service testing
- [x] Service integration testing
- [ ] Centralized log collection
- [ ] Metrics and observability
- [ ] Advanced failure injection
- [ ] Incident detection engine
- [ ] AI-powered root cause analysis
- [ ] Incident intelligence dashboard
- [ ] Performance benchmarking

## Project Status

Currently under active development.

**Current phase:** Microservice Architecture,
Failure Simulation & Automated Testing.

AI-powered analysis and centralized observability
are planned for subsequent development phases.

## Author

**Sude Nur Yağ**

Software Engineer

GitHub: https://github.com/sudetkgl
# FaultLens

![Backend CI](https://github.com/sudetkgl/faultlens/actions/workflows/backend-ci.yml/badge.svg)
![Docker CI](https://github.com/sudetkgl/faultlens/actions/workflows/docker-ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

### AI-Powered Incident Intelligence & Root Cause Analysis Platform

FaultLens is an intelligent observability platform designed to detect
system anomalies, analyze service dependencies, identify probable root
causes, and provide evidence-based incident recommendations.

## Project Vision

Modern distributed systems generate large volumes of metrics, logs,
and traces. FaultLens aims to transform this telemetry into actionable
insights and reduce the time required to diagnose system failures.

## Planned Features

- Real-time system monitoring
- Machine learning-based anomaly detection
- Graph-based root cause analysis
- Interactive service dependency mapping
- AI-powered incident recommendations
- Controlled failure simulation
- Incident timeline and automated reporting
- Automated testing and CI/CD pipelines

## Planned Technology Stack

| Layer | Technologies |
| --- | --- |
| Backend | Python, FastAPI |
| Frontend | React, TypeScript, Tailwind CSS |
| Machine Learning | Scikit-learn |
| Database | PostgreSQL, Redis |
| Observability | Prometheus, OpenTelemetry, Grafana |
| Infrastructure | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Testing | Pytest |

## Docker Infrastructure

FaultLens provides a containerized backend environment
with security-focused configuration and automated validation.

### Infrastructure Features

- Multi-stage Docker builds
- Lightweight Python 3.12 base image
- Non-root container execution
- Automated container health checks
- Docker Compose orchestration
- Read-only root filesystem
- Linux capability restrictions
- CPU, memory and process limits
- Container log rotation
- Automated Docker CI pipeline

### Running with Docker

Build and start the application:

```bash
docker compose up -d --build
```

Check service status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f backend
```

Stop the application:

```bash
docker compose down
```

### API Access

| Endpoint | URL |
|---|---|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/api/v1/health |

### Initial Resource Baseline

The following measurements were recorded locally
under idle conditions without load testing.

| Metric | Value |
|---|---|
| Image disk usage | 213 MB |
| CPU usage | 0.15% |
| Memory usage | 40.38 MiB |
| Memory limit | 512 MiB |
| CPU limit | 1 CPU |
| Process limit | 100 |
| Container user | UID 10001 |
| Health status | Healthy |

These measurements serve as an initial reference
for future performance and optimization experiments.

## Project Status

Currently under active development.

**Current phase:** Docker Infrastructure & Container Security

## Author

Sude Nur Yağ

Software Engineer

GitHub: https://github.com/sudetkgl
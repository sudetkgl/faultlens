# Stage 1: Build dependencies
FROM python:3.12-slim AS builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

RUN python -m venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH"

COPY backend/requirements.txt .

RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements.txt


# Stage 2: Runtime environment
FROM python:3.12-slim AS runtime

LABEL org.opencontainers.image.title="FaultLens Backend" \
      org.opencontainers.image.description="AI-Powered Incident Intelligence Platform" \
      org.opencontainers.image.version="0.1.0" \
      org.opencontainers.image.source="https://github.com/sudetkgl/faultlens"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    ENVIRONMENT=production \
    DEBUG=False

WORKDIR /app

# Create a non-root user
RUN groupadd --gid 10001 faultlens \
    && useradd --uid 10001 \
       --gid faultlens \
       --create-home \
       --shell /usr/sbin/nologin \
       faultlens

# Copy dependencies from the builder stage
COPY --from=builder /opt/venv /opt/venv

# Copy application source code
COPY --chown=faultlens:faultlens backend/app ./app

# Run the application as a non-root user
USER faultlens

EXPOSE 8000

# Container health check
HEALTHCHECK --interval=30s --timeout=5s \
    --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=3)" || exit 1

# Start the FastAPI application
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
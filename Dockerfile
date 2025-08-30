# Production Dockerfile for ver 3 app

FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System deps (minimal). Add build tools only if needed for native wheels.
RUN apt-get update -y && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies first for better layer caching
COPY ["versions/ver 3/domain_reseller/requirements.txt", "/app/requirements.txt"]
RUN python -m pip install --upgrade pip && \
    pip install -r /app/requirements.txt && \
    pip install gunicorn

# Copy application (JSON-array COPY handles spaces in path)
COPY ["versions/ver 3/domain_reseller/", "/app/"]

# Entrypoint script (runs DB migrations, then starts gunicorn)
COPY ["versions/ver 3/domain_reseller/docker/entrypoint.sh", "/app/entrypoint.sh"]
RUN chmod +x /app/entrypoint.sh

# Non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Environment defaults (override via --env-file or -e)
ENV FLASK_ENV=production \
    PYTHONPATH=/app

# Default command for gunicorn; entrypoint will exec this
ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["gunicorn_default"]

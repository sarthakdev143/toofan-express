# Toofan Express — Base Python service image
FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        libxml2-dev \
        libxslt1-dev \
        libjpeg-dev \
        zlib1g-dev \
        libfreetype6-dev \
        ghostscript \
        poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install uv for fast dependency resolution
RUN pip install --no-cache-dir uv

# Copy shared package first for layer caching
COPY packages/shared /app/shared

# Service-specific pyproject.toml is copied at build time
COPY services/${SERVICE_NAME}/pyproject.toml /app/pyproject.toml
RUN uv pip install --system -e /app/shared && uv pip install --system -r /app/pyproject.toml

COPY services/${SERVICE_NAME}/app /app/app

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

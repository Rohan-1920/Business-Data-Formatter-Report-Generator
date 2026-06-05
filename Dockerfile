# syntax=docker/dockerfile:1
# Business Data Formatter & Report Generator — production image

FROM python:3.12-slim-bookworm AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Matplotlib cache + runtime dirs (non-root writable)
ENV MPLCONFIGDIR=/tmp/matplotlib \
    OUTPUT_DIR=/app/output \
    PYTHONPATH=/app:/app/src

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1000 appuser \
    && useradd --uid 1000 --gid appuser --create-home appuser \
    && mkdir -p /app/output /tmp/matplotlib \
    && chown -R appuser:appuser /app /tmp/matplotlib

# --- Dependencies ---
FROM base AS dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# --- Application ---
FROM dependencies AS runtime
COPY --chown=appuser:appuser . .

USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Render sets PORT; default 8501 for local Docker
CMD ["sh", "-c", "streamlit run streamlit_app.py \
    --server.port=${PORT:-8501} \
    --server.address=0.0.0.0 \
    --server.headless=true \
    --browser.gatherUsageStats=false \
    --server.enableXsrfProtection=true"]

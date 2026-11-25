# Multi-stage / Production Dockerfile for Vault 9: Deep Research AI Agent
# Compliant with RiSE Capstone Deliverable 3 (Single-command deployment)

FROM python:3.11-slim-bookworm

# Set runtime environment flags
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000

# Install minimal OS dependencies for network & healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Step 1: Copy dependencies first to maximize Docker layer cache
COPY requirements.txt .

# Install Python packages
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Step 2: Copy application modules and frontend
COPY src/ /app/src/
COPY ui/ /app/ui/
COPY README.md /app/README.md

# Expose port for FastAPI backend and Vault 9 UI
EXPOSE 8000

# Docker healthcheck pinging the /health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Launch FastAPI ASGI server with uvicorn
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

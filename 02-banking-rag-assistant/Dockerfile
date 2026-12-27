FROM python:3.12.10-slim

# Configure Python runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install pinned dependencies
COPY requirements-lock.txt .
RUN pip install --no-cache-dir -r requirements-lock.txt

# Create a non-root application user
RUN groupadd --system appuser && \
    useradd --system --gid appuser appuser

# Copy application source code
COPY --chown=appuser:appuser app/ ./app/

# Run without root privileges
USER appuser

EXPOSE 8000

# Start FastAPI application
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
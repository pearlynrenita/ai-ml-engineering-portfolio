# Use a lightweight Python base image
FROM python:3.12.10-slim-bookworm

# Configure Python runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Set application working directory
WORKDIR /app

# Install Linux runtime dependency for XGBoost
RUN apt-get update && \
    apt-get install -y --no-install-recommends libgomp1 && \
    rm -rf /var/lib/apt/lists/*

# Copy production dependency file
COPY requirements-prod.txt .

# Install Python dependencies
RUN python -m pip install --timeout 300 --retries 10 -r requirements-prod.txt

# Copy application source code
COPY app/ ./app/

# Copy final trained ML model
COPY models/credit_risk_model.joblib ./models/credit_risk_model.joblib

# Create a non-root user for security
RUN groupadd --system appgroup && \
    useradd --system --gid appgroup appuser

# Run the application as a non-root user
USER appuser

# Document the application port
EXPOSE 8000

# Start FastAPI using Uvicorn
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
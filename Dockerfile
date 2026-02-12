# Production-ready Dockerfile for sales pipeline
FROM python:3.11-slim

# Labels for image metadata
LABEL maintainer="data-team@retailpulse.com"
LABEL version="1.0"
LABEL description="Sales data processing pipeline"

# Set working directory
WORKDIR /app

# Copy requirements first (layer caching optimization)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/
COPY pipeline.py .

# Create non-root user for security
RUN useradd -m -r pipeline_user && \
    chown -R pipeline_user:pipeline_user /app

# Switch to non-root user
USER pipeline_user

# Environment variables (configuration, not secrets)
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIPELINE_ENV=production
ENV LOG_LEVEL=INFO

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import pandas; print('healthy')" || exit 1

# Run pipeline
CMD ["python", "pipeline.py"]

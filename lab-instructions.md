# Lab 12: Containerizing a Data Pipeline with Docker

**Duration:** 60 minutes  
**Format:** Hands-on Lab  
**Tools:** Docker, Docker Compose, Python

---

## Overview

In this lab, you will containerize a complete data pipeline that:
1. Builds a **production-ready Docker image**
2. Runs a **data transformation pipeline** in a container
3. Uses **Docker Compose** to orchestrate pipeline + database
4. Implements **production patterns** (non-root user, health checks)
5. Demonstrates **environment consistency** across configurations

By the end, you'll have a fully containerized data pipeline that runs identically anywhere.

---

## Learning Objectives

By the end of this lab, you will be able to:

1. Write production-ready Dockerfiles
2. Build and run Docker images
3. Use Docker Compose for multi-container applications
4. Pass configuration via environment variables
5. Debug containerized applications

---

## Scenario

RetailPulse's data team has a Python pipeline that processes sales data. Currently, it only runs on the data scientist's laptop because of dependency issues on the production server.

Your task: Containerize the pipeline so it runs consistently in development, staging, and production environments.

---

## Part 0: Environment Setup (5 minutes)

### Step 1: Verify Docker Installation

```bash
docker --version
# Docker version 24.x.x or later

docker-compose --version
# Docker Compose version v2.x.x or later
```

If Docker is not installed, follow [Docker Desktop installation](https://docs.docker.com/desktop/).

### Step 2: Create Project Directory

```bash
mkdir -p ~/docker-lab
cd ~/docker-lab
```

### Step 3: Create Project Structure

```bash
mkdir -p src data
touch Dockerfile docker-compose.yml requirements.txt
touch pipeline.py src/transforms.py
```

---

## Part 1: Create the Data Pipeline (10 minutes)

### Task 1.1: Create Requirements File

Create `requirements.txt`:

```
pandas==2.1.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
python-dotenv==1.0.0
```

### Task 1.2: Create Transform Module

Create `src/transforms.py`:

```python
"""Data transformation functions for sales pipeline."""
import pandas as pd
from datetime import datetime


def load_sales_data() -> pd.DataFrame:
    """Generate sample sales data."""
    data = {
        "order_id": range(1001, 1021),
        "customer_id": [f"C{i % 5 + 1:03d}" for i in range(20)],
        "product": ["Widget A", "Widget B", "Gadget X", "Gadget Y"] * 5,
        "quantity": [1, 2, 3, 1, 2, 5, 1, 3, 2, 4] * 2,
        "unit_price": [10.99, 24.99, 15.50, 99.99, 10.99, 
                       24.99, 15.50, 99.99, 10.99, 24.99] * 2,
        "order_date": pd.date_range("2024-01-01", periods=20, freq="D"),
    }
    return pd.DataFrame(data)


def calculate_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Add total amount column."""
    df = df.copy()
    df["total_amount"] = df["quantity"] * df["unit_price"]
    return df


def add_customer_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Add customer-level aggregations."""
    df = df.copy()
    
    # Customer total spend
    customer_totals = df.groupby("customer_id")["total_amount"].sum()
    df["customer_total_spend"] = df["customer_id"].map(customer_totals)
    
    # Customer order count
    customer_counts = df.groupby("customer_id")["order_id"].count()
    df["customer_order_count"] = df["customer_id"].map(customer_counts)
    
    return df


def flag_high_value_orders(df: pd.DataFrame, threshold: float = 50.0) -> pd.DataFrame:
    """Flag orders above threshold."""
    df = df.copy()
    df["is_high_value"] = df["total_amount"] > threshold
    return df


def add_processing_metadata(df: pd.DataFrame, environment: str) -> pd.DataFrame:
    """Add processing metadata."""
    df = df.copy()
    df["processed_at"] = datetime.now()
    df["environment"] = environment
    return df
```

### Task 1.3: Create Main Pipeline

Create `pipeline.py`:

```python
"""
Sales data pipeline - containerized version.

This pipeline:
1. Loads sales data
2. Calculates totals and metrics
3. Flags high-value orders
4. Saves results to PostgreSQL
"""
import os
import sys
import logging
from datetime import datetime

import pandas as pd
from sqlalchemy import create_engine

from src.transforms import (
    load_sales_data,
    calculate_totals,
    add_customer_metrics,
    flag_high_value_orders,
    add_processing_metadata,
)

# Configure logging
logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def get_database_url() -> str:
    """Get database URL from environment."""
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        logger.error("DATABASE_URL environment variable not set")
        sys.exit(1)
    return db_url


def run_pipeline():
    """Execute the data pipeline."""
    environment = os.environ.get("PIPELINE_ENV", "development")
    high_value_threshold = float(os.environ.get("HIGH_VALUE_THRESHOLD", "50.0"))
    
    logger.info(f"Starting pipeline in {environment} environment")
    logger.info(f"High value threshold: ${high_value_threshold}")
    
    # Step 1: Load data
    logger.info("Step 1: Loading sales data...")
    df = load_sales_data()
    logger.info(f"Loaded {len(df)} orders")
    
    # Step 2: Calculate totals
    logger.info("Step 2: Calculating totals...")
    df = calculate_totals(df)
    
    # Step 3: Add customer metrics
    logger.info("Step 3: Adding customer metrics...")
    df = add_customer_metrics(df)
    
    # Step 4: Flag high-value orders
    logger.info("Step 4: Flagging high-value orders...")
    df = flag_high_value_orders(df, threshold=high_value_threshold)
    high_value_count = df["is_high_value"].sum()
    logger.info(f"Found {high_value_count} high-value orders")
    
    # Step 5: Add metadata
    logger.info("Step 5: Adding processing metadata...")
    df = add_processing_metadata(df, environment)
    
    # Step 6: Save to database
    logger.info("Step 6: Saving to database...")
    db_url = get_database_url()
    engine = create_engine(db_url)
    
    df.to_sql(
        "processed_sales",
        engine,
        if_exists="replace",
        index=False
    )
    logger.info(f"Saved {len(df)} rows to 'processed_sales' table")
    
    # Summary
    logger.info("=" * 50)
    logger.info("PIPELINE COMPLETE")
    logger.info(f"  Environment: {environment}")
    logger.info(f"  Total orders: {len(df)}")
    logger.info(f"  High-value orders: {high_value_count}")
    logger.info(f"  Total revenue: ${df['total_amount'].sum():.2f}")
    logger.info("=" * 50)
    
    return df


if __name__ == "__main__":
    run_pipeline()
```

### Task 1.4: Test Locally (Optional)

If you have PostgreSQL running locally:
```bash
export DATABASE_URL="postgresql://user:pass@localhost:5432/db"
python pipeline.py
```

---

## Part 2: Write the Dockerfile (15 minutes)

### Task 2.1: Create Basic Dockerfile

Create `Dockerfile`:

```dockerfile
# Base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements first (layer caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/
COPY pipeline.py .

# Default command
CMD ["python", "pipeline.py"]
```

### Task 2.2: Build the Image

```bash
docker build -t sales-pipeline:v1 .
```

**Expected output:**
```
[+] Building X.Xs (8/8) FINISHED
 => [1/5] FROM python:3.11-slim
 => [2/5] WORKDIR /app
 => [3/5] COPY requirements.txt .
 => [4/5] RUN pip install --no-cache-dir -r requirements.txt
 => [5/5] COPY src/ ./src/
 => exporting to image
```

### Task 2.3: Verify Image

```bash
docker images | grep sales-pipeline
# sales-pipeline   v1   abc123   X seconds ago   XXX MB
```

### Task 2.4: Upgrade to Production Dockerfile

Update `Dockerfile` with production best practices:

```dockerfile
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
```

### Task 2.5: Rebuild Production Image

```bash
docker build -t sales-pipeline:v2 .
```

---

## Part 3: Docker Compose Setup (15 minutes)

### Task 3.1: Create Docker Compose File

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL database
  postgres:
    image: postgres:15
    container_name: pipeline-postgres
    environment:
      POSTGRES_USER: pipeline
      POSTGRES_PASSWORD: pipeline_secret
      POSTGRES_DB: sales_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U pipeline -d sales_db"]
      interval: 5s
      timeout: 5s
      retries: 5

  # Data pipeline
  pipeline:
    build: .
    container_name: sales-pipeline
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      DATABASE_URL: postgresql://pipeline:pipeline_secret@postgres:5432/sales_db
      PIPELINE_ENV: development
      LOG_LEVEL: INFO
      HIGH_VALUE_THRESHOLD: "50.0"

volumes:
  postgres_data:
```

### Task 3.2: Start Services

```bash
docker-compose up
```

**Expected output:**
```
[+] Running 2/2
 ✔ Container pipeline-postgres  Healthy
 ✔ Container sales-pipeline     Started
sales-pipeline  | 2024-02-09 10:00:00 - INFO - Starting pipeline in development environment
sales-pipeline  | 2024-02-09 10:00:00 - INFO - High value threshold: $50.0
sales-pipeline  | 2024-02-09 10:00:00 - INFO - Step 1: Loading sales data...
...
sales-pipeline  | 2024-02-09 10:00:01 - INFO - PIPELINE COMPLETE
sales-pipeline  |   Environment: development
sales-pipeline  |   Total orders: 20
sales-pipeline  |   High-value orders: 8
sales-pipeline  |   Total revenue: $784.60
```

### Task 3.3: Verify Data in Database

Open another terminal:

```bash
# Connect to PostgreSQL container
docker exec -it pipeline-postgres psql -U pipeline -d sales_db

# Query results
SELECT order_id, customer_id, total_amount, is_high_value 
FROM processed_sales 
LIMIT 5;

# Check customer metrics
SELECT DISTINCT customer_id, customer_total_spend, customer_order_count
FROM processed_sales
ORDER BY customer_total_spend DESC;

# Exit
\q
```

### Task 3.4: Stop Services

```bash
docker-compose down
```

---

## Part 4: Environment Configuration (10 minutes)

### Task 4.1: Create Environment Files

Create `.env.development`:

```bash
PIPELINE_ENV=development
LOG_LEVEL=DEBUG
HIGH_VALUE_THRESHOLD=50.0
```

Create `.env.production`:

```bash
PIPELINE_ENV=production
LOG_LEVEL=INFO
HIGH_VALUE_THRESHOLD=100.0
```

### Task 4.2: Update Docker Compose for Environment Files

Update `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    container_name: pipeline-postgres
    environment:
      POSTGRES_USER: pipeline
      POSTGRES_PASSWORD: pipeline_secret
      POSTGRES_DB: sales_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U pipeline -d sales_db"]
      interval: 5s
      timeout: 5s
      retries: 5

  pipeline:
    build: .
    container_name: sales-pipeline
    depends_on:
      postgres:
        condition: service_healthy
    env_file:
      - .env.development  # Change to .env.production for prod
    environment:
      DATABASE_URL: postgresql://pipeline:pipeline_secret@postgres:5432/sales_db

volumes:
  postgres_data:
```

### Task 4.3: Run with Different Environments

**Development:**
```bash
docker-compose up
# Uses .env.development (DEBUG logging, $50 threshold)
```

**Production (override):**
```bash
docker-compose --env-file .env.production up
# Or override inline:
docker-compose run -e PIPELINE_ENV=production -e HIGH_VALUE_THRESHOLD=100.0 pipeline
```

---

## Part 5: Debugging Containers (5 minutes)

### Task 5.1: View Logs

```bash
# All services
docker-compose logs

# Specific service
docker-compose logs pipeline

# Follow logs in real-time
docker-compose logs -f pipeline
```

### Task 5.2: Execute Commands in Running Container

```bash
# Open shell in running container
docker-compose exec pipeline bash

# Or if container isn't running:
docker-compose run pipeline bash
```

### Task 5.3: Inspect Container

```bash
# View container details
docker inspect sales-pipeline

# View resource usage
docker stats
```

---

## Stretch Goals (Optional)

### Stretch 1: Multi-Stage Build

Create a smaller production image:

```dockerfile
# Build stage
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Production stage
FROM python:3.11-slim
WORKDIR /app

# Copy only installed packages
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

COPY src/ ./src/
COPY pipeline.py .

CMD ["python", "pipeline.py"]
```

### Stretch 2: Add pgAdmin

Add a web UI for PostgreSQL:

```yaml
  pgadmin:
    image: dpage/pgadmin4
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@retailpulse.com
      PGADMIN_DEFAULT_PASSWORD: admin
    ports:
      - "8080:80"
    depends_on:
      - postgres
```

Access at http://localhost:8080

### Stretch 3: Scheduled Pipeline Runs

Add a cron-like scheduler:

```yaml
  scheduler:
    build: .
    command: >
      sh -c "while true; do
        python pipeline.py;
        echo 'Sleeping 1 hour...';
        sleep 3600;
      done"
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      DATABASE_URL: postgresql://pipeline:pipeline_secret@postgres:5432/sales_db
```

---

## Submission Checklist

Before completing the lab, verify:

- [ ] Pipeline code created (pipeline.py, transforms.py)
- [ ] Dockerfile builds successfully
- [ ] Docker Compose starts both services
- [ ] Pipeline writes data to PostgreSQL
- [ ] Data queryable in database
- [ ] Environment variables work correctly
- [ ] Logs viewable with docker-compose logs

---

## Key Concepts Applied

| Concept | Where Applied |
|---------|---------------|
| Layer caching | requirements.txt copied before source |
| Non-root user | pipeline_user created in Dockerfile |
| Health checks | PostgreSQL readiness check |
| Service networking | Pipeline connects to `postgres:5432` |
| Volume persistence | postgres_data named volume |
| Environment configuration | .env files and docker-compose |

---

## Cleanup

```bash
# Stop and remove containers
docker-compose down

# Also remove volumes (deletes database data)
docker-compose down -v

# Remove built images
docker rmi sales-pipeline:v1 sales-pipeline:v2
```

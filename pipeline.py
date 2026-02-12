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

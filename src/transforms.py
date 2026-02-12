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

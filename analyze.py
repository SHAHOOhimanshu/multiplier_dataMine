"""
analyze.py — Data analysis and aggregation.
Reads cleaned data from data/processed/, outputs analysis CSVs to data/analysis/.
"""

import os
import pandas as pd
from datetime import datetime, timedelta

PROCESSED_DIR = os.path.join("data", "processed")
RAW_DIR = os.path.join("data", "raw")
ANALYSIS_DIR = os.path.join("data", "analysis")
os.makedirs(ANALYSIS_DIR, exist_ok=True)


def load_data():
    """Load cleaned and reference datasets."""
    customers = pd.read_csv(os.path.join(PROCESSED_DIR, "customers_clean.csv"))
    orders = pd.read_csv(os.path.join(PROCESSED_DIR, "orders_clean.csv"))
    products = pd.read_csv(os.path.join(RAW_DIR, "products.csv"))
    return customers, orders, products


def merge_data(customers, orders, products):
    """Merge orders with customers and products."""
    # Merge orders + customers
    merged = orders.merge(customers, on="customer_id", how="left", suffixes=("", "_cust"))

    # Merge with products on product name
    merged = merged.merge(
        products, left_on="product", right_on="product_name", how="left"
    )
    return merged


def monthly_revenue(merged):
    """Group revenue by order_year_month."""
    result = (
        merged[merged["status"] == "completed"]
        .groupby("order_year_month")["amount"]
        .sum()
        .reset_index()
        .rename(columns={"amount": "revenue"})
        .sort_values("order_year_month")
    )
    path = os.path.join(ANALYSIS_DIR, "monthly_revenue.csv")
    result.to_csv(path, index=False)
    print(f"  ✔ monthly_revenue.csv     — {len(result)} rows")
    return result


def top_customers(merged):
    """Top 10 customers by total spend."""
    result = (
        merged[merged["status"] == "completed"]
        .groupby(["customer_id", "name"])["amount"]
        .sum()
        .reset_index()
        .rename(columns={"amount": "total_spent"})
        .sort_values("total_spent", ascending=False)
        .head(10)
    )
    result["total_spent"] = result["total_spent"].round(2)
    path = os.path.join(ANALYSIS_DIR, "top_customers.csv")
    result.to_csv(path, index=False)
    print(f"  ✔ top_customers.csv       — {len(result)} rows")
    return result


def category_performance(merged):
    """Revenue, avg order value, and order count by product category."""
    completed = merged[merged["status"] == "completed"]
    result = (
        completed.groupby("category")
        .agg(
            total_revenue=("amount", "sum"),
            avg_order_value=("amount", "mean"),
            num_orders=("amount", "count"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )
    result["total_revenue"] = result["total_revenue"].round(2)
    result["avg_order_value"] = result["avg_order_value"].round(2)
    path = os.path.join(ANALYSIS_DIR, "category_performance.csv")
    result.to_csv(path, index=False)
    print(f"  ✔ category_performance.csv — {len(result)} rows")
    return result


def regional_analysis(merged, customers):
    """Customers, orders, and revenue per region."""
    # Count customers per region
    cust_per_region = (
        customers.groupby("region")["customer_id"]
        .nunique()
        .reset_index()
        .rename(columns={"customer_id": "num_customers"})
    )

    # Orders and revenue per region
    completed = merged[merged["status"] == "completed"]
    orders_per_region = (
        completed.groupby("region")
        .agg(num_orders=("order_id", "count"), total_revenue=("amount", "sum"))
        .reset_index()
    )

    result = cust_per_region.merge(orders_per_region, on="region", how="left").fillna(0)
    result["total_revenue"] = result["total_revenue"].round(2)
    result["num_orders"] = result["num_orders"].astype(int)

    path = os.path.join(ANALYSIS_DIR, "regional_analysis.csv")
    result.to_csv(path, index=False)
    print(f"  ✔ regional_analysis.csv   — {len(result)} rows")
    return result


def churn_detection(merged):
    """Identify customers with no completed order in the last 90 days."""
    merged["order_date"] = pd.to_datetime(merged["order_date"])
    latest_date = merged["order_date"].max()
    cutoff = latest_date - timedelta(days=90)

    completed = merged[merged["status"] == "completed"]

    # Last completed order per customer
    last_order = (
        completed.groupby(["customer_id", "name"])["order_date"]
        .max()
        .reset_index()
        .rename(columns={"order_date": "last_completed_order"})
    )

    churned = last_order[last_order["last_completed_order"] < cutoff].copy()
    churned["days_since_last_order"] = (latest_date - churned["last_completed_order"]).dt.days
    churned["last_completed_order"] = churned["last_completed_order"].dt.strftime("%Y-%m-%d")
    churned = churned.sort_values("days_since_last_order", ascending=False)

    path = os.path.join(ANALYSIS_DIR, "churned_customers.csv")
    churned.to_csv(path, index=False)
    print(f"  ✔ churned_customers.csv   — {len(churned)} rows")
    return churned


if __name__ == "__main__":
    print("=" * 60)
    print("  DATA ANALYZER — Generating analysis outputs")
    print("=" * 60)

    customers, orders, products = load_data()
    print(f"\n  Loaded: {len(customers)} customers, {len(orders)} orders, {len(products)} products")

    merged = merge_data(customers, orders, products)
    print(f"  Merged dataset: {len(merged)} rows\n")

    monthly_revenue(merged)
    top_customers(merged)
    category_performance(merged)
    regional_analysis(merged, customers)
    churn_detection(merged)

    print(f"\n  All outputs saved to {ANALYSIS_DIR}/")
    print("=" * 60)

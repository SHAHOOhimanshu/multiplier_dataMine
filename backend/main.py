"""
backend/main.py — FastAPI backend serving analysis data as JSON.
"""

import os
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="DataMine Analytics API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Path to analysis outputs (relative to where uvicorn is run from backend/)
ANALYSIS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "analysis")


def read_csv_as_records(filename: str) -> list[dict]:
    """Read a CSV file and return as list of dicts."""
    path = os.path.join(ANALYSIS_DIR, filename)
    df = pd.read_csv(path)
    return df.to_dict(orient="records")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/revenue")
def get_revenue():
    """Monthly revenue data."""
    return read_csv_as_records("monthly_revenue.csv")


@app.get("/api/top-customers")
def get_top_customers():
    """Top 10 customers by total spend."""
    return read_csv_as_records("top_customers.csv")


@app.get("/api/categories")
def get_categories():
    """Category performance metrics."""
    return read_csv_as_records("category_performance.csv")


@app.get("/api/regions")
def get_regions():
    """Regional analysis data."""
    return read_csv_as_records("regional_analysis.csv")

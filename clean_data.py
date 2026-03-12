"""
clean_data.py — Clean raw CSV datasets using Pandas.
Reads from data/raw/, outputs to data/processed/.
"""

import os
import re
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

# Status normalization mapping
STATUS_MAP = {
    "completed": "completed",
    "done": "completed",
    "pending": "pending",
    "processing": "pending",
    "cancelled": "cancelled",
    "canceled": "cancelled",
    "refunded": "refunded",
    "returned": "refunded",
}


def clean_customers():
    """Clean customers.csv and return a summary dict."""
    print("\n" + "─" * 60)
    print("  Cleaning customers.csv")
    print("─" * 60)

    df = pd.read_csv(os.path.join(RAW_DIR, "customers.csv"), dtype=str)
    original_count = len(df)

    # 1. Parse signup_date with mixed formats
    df["signup_date"] = pd.to_datetime(df["signup_date"], format="mixed", dayfirst=True)

    # 2. Remove duplicates — keep latest signup_date per customer_id
    df = df.sort_values("signup_date", ascending=False)
    dupes_removed = df.duplicated(subset=["customer_id"], keep="first").sum()
    df = df.drop_duplicates(subset=["customer_id"], keep="first")

    # 3. Trim whitespace from name and region
    df["name"] = df["name"].str.strip()
    df["region"] = df["region"].str.strip()

    # 4. Replace missing/empty region with "Unknown"
    df["region"] = df["region"].replace({"": "Unknown", None: "Unknown"})
    df["region"] = df["region"].fillna("Unknown")

    # 5. Lowercase emails
    df["email"] = df["email"].str.lower().str.strip()

    # 6. Validate email and add is_valid_email column
    df["is_valid_email"] = df["email"].apply(
        lambda x: bool(EMAIL_REGEX.match(str(x))) if pd.notna(x) and x else False
    )

    # 7. Normalize signup_date to YYYY-MM-DD string
    df["signup_date"] = df["signup_date"].dt.strftime("%Y-%m-%d")

    # Save
    out_path = os.path.join(PROCESSED_DIR, "customers_clean.csv")
    df.to_csv(out_path, index=False)

    invalid_emails = (~df["is_valid_email"]).sum()
    unknown_regions = (df["region"] == "Unknown").sum()

    summary = {
        "original_rows": original_count,
        "duplicates_removed": dupes_removed,
        "final_rows": len(df),
        "invalid_emails": int(invalid_emails),
        "unknown_regions": int(unknown_regions),
    }

    print(f"  Original rows:      {summary['original_rows']}")
    print(f"  Duplicates removed: {summary['duplicates_removed']}")
    print(f"  Invalid emails:     {summary['invalid_emails']}")
    print(f"  Unknown regions:    {summary['unknown_regions']}")
    print(f"  Final rows:         {summary['final_rows']}")
    print(f"  Saved → {out_path}")

    return summary


def clean_orders():
    """Clean orders.csv and return a summary dict."""
    print("\n" + "─" * 60)
    print("  Cleaning orders.csv")
    print("─" * 60)

    df = pd.read_csv(os.path.join(RAW_DIR, "orders.csv"), dtype=str)
    original_count = len(df)

    # 1. Drop rows where BOTH customer_id AND order_id are null/empty
    both_null = (
        df["customer_id"].replace("", pd.NA).isna()
        & df["order_id"].replace("", pd.NA).isna()
    )
    rows_dropped = both_null.sum()
    df = df[~both_null].copy()

    # 2. Parse order_date with mixed formats
    df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", dayfirst=True)

    # 3. Convert amount to numeric
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # 4. Fill missing amount with median amount per product
    median_by_product = df.groupby("product")["amount"].transform("median")
    global_median = df["amount"].median()
    df["amount"] = df["amount"].fillna(median_by_product).fillna(global_median)
    df["amount"] = df["amount"].round(2)

    # 5. Normalize status
    df["status"] = df["status"].str.lower().str.strip().map(STATUS_MAP)
    # Any unmapped statuses default to "pending"
    df["status"] = df["status"].fillna("pending")

    # 6. Add order_year_month column
    df["order_year_month"] = df["order_date"].dt.to_period("M").astype(str)

    # 7. Format order_date as YYYY-MM-DD
    df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")

    # Save
    out_path = os.path.join(PROCESSED_DIR, "orders_clean.csv")
    df.to_csv(out_path, index=False)

    summary = {
        "original_rows": original_count,
        "rows_dropped_both_null": int(rows_dropped),
        "amounts_filled": int(df["amount"].isna().sum()),  # should be 0 now
        "final_rows": len(df),
        "status_distribution": df["status"].value_counts().to_dict(),
    }

    print(f"  Original rows:            {summary['original_rows']}")
    print(f"  Dropped (both IDs null):  {summary['rows_dropped_both_null']}")
    print(f"  Final rows:               {summary['final_rows']}")
    print(f"  Status distribution:")
    for status, count in summary["status_distribution"].items():
        print(f"    {status:12s} → {count}")
    print(f"  Saved → {out_path}")

    return summary


if __name__ == "__main__":
    print("=" * 60)
    print("  DATA CLEANER — Processing raw datasets")
    print("=" * 60)

    cust_summary = clean_customers()
    order_summary = clean_orders()

    print("\n" + "=" * 60)
    print("  CLEANING SUMMARY REPORT")
    print("=" * 60)
    print(f"\n  Customers: {cust_summary['original_rows']} → {cust_summary['final_rows']} "
          f"({cust_summary['duplicates_removed']} duplicates removed)")
    print(f"  Orders:    {order_summary['original_rows']} → {order_summary['final_rows']} "
          f"({order_summary['rows_dropped_both_null']} rows dropped)")
    print(f"\n  Output files in: {PROCESSED_DIR}/")
    print("=" * 60)

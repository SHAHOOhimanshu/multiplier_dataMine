"""
generate_data.py — Generate realistic sample CSV datasets with intentional data quality issues.
Outputs: data/raw/customers.csv, data/raw/orders.csv, data/raw/products.csv
"""

import os
import csv
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()
random.seed(42)
Faker.seed(42)

RAW_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# ─── Products (clean reference table) ──────────────────────────────────────────

PRODUCTS = [
    ("P001", "Wireless Mouse", "Electronics", 29.99),
    ("P002", "Mechanical Keyboard", "Electronics", 79.99),
    ("P003", "USB-C Hub", "Electronics", 49.99),
    ("P004", "Monitor Stand", "Accessories", 34.99),
    ("P005", "Laptop Sleeve", "Accessories", 24.99),
    ("P006", "Webcam HD", "Electronics", 59.99),
    ("P007", "Desk Lamp", "Office", 39.99),
    ("P008", "Ergonomic Chair", "Furniture", 299.99),
    ("P009", "Standing Desk", "Furniture", 499.99),
    ("P010", "Notebook Pack", "Office", 12.99),
    ("P011", "Wireless Charger", "Electronics", 19.99),
    ("P012", "Mouse Pad XL", "Accessories", 14.99),
    ("P013", "Cable Organizer", "Accessories", 9.99),
    ("P014", "Bluetooth Speaker", "Electronics", 44.99),
    ("P015", "Whiteboard", "Office", 54.99),
    ("P016", "Filing Cabinet", "Furniture", 149.99),
    ("P017", "Desk Organizer", "Office", 22.99),
    ("P018", "Power Strip", "Electronics", 27.99),
    ("P019", "Footrest", "Furniture", 44.99),
    ("P020", "Headphone Stand", "Accessories", 18.99),
]


def write_products():
    path = os.path.join(RAW_DIR, "products.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["product_id", "product_name", "category", "unit_price"])
        for row in PRODUCTS:
            writer.writerow(row)
    print(f"✔ products.csv  — {len(PRODUCTS)} rows → {path}")


# ─── Helpers ───────────────────────────────────────────────────────────────────

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y", "%Y/%m/%d", "%d-%b-%Y"]
REGIONS = ["North", "South", "East", "West", "Central", None]  # None = missing


def random_date(start_year=2022, end_year=2025):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    d = start + timedelta(days=random.randint(0, (end - start).days))
    fmt = random.choice(DATE_FORMATS)
    return d.strftime(fmt), d


def make_dirty_name(name: str) -> str:
    """Sometimes add leading/trailing whitespace."""
    r = random.random()
    if r < 0.15:
        return f"  {name}"
    elif r < 0.30:
        return f"{name}  "
    elif r < 0.40:
        return f"  {name}  "
    return name


def make_dirty_email(email: str) -> str:
    """Sometimes corrupt the email."""
    r = random.random()
    if r < 0.08:
        return email.replace("@", "AT")  # invalid
    elif r < 0.14:
        return email.replace(".", "")    # missing dot
    elif r < 0.18:
        return ""                        # blank
    elif r < 0.30:
        return email.upper()            # uppercase (valid but messy)
    return email


# ─── Customers ─────────────────────────────────────────────────────────────────

def write_customers(n=220):
    """Generate n customers with ~10% duplicates and various data issues."""
    path = os.path.join(RAW_DIR, "customers.csv")

    rows = []
    for i in range(1, n + 1):
        cid = f"C{i:04d}"
        name = make_dirty_name(fake.name())
        email = make_dirty_email(fake.email())
        region = random.choice(REGIONS)
        date_str, _ = random_date(2021, 2025)
        rows.append([cid, name, email, region or "", date_str])

    # Inject ~20 duplicates (same customer_id, different data)
    for _ in range(20):
        orig = random.choice(rows[:n])
        dup = orig.copy()
        dup[2] = make_dirty_email(fake.email())       # different email
        dup[4], _ = random_date(2023, 2025)             # newer signup date
        rows.append(dup)

    random.shuffle(rows)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["customer_id", "name", "email", "region", "signup_date"])
        writer.writerows(rows)

    print(f"✔ customers.csv — {len(rows)} rows → {path}")


# ─── Orders ────────────────────────────────────────────────────────────────────

RAW_STATUSES = [
    "completed", "Completed", "COMPLETED", "done", "Done",
    "pending", "Pending", "PENDING", "processing",
    "cancelled", "Cancelled", "canceled", "Canceled", "CANCELLED",
    "refunded", "Refunded", "REFUNDED", "returned",
]


def write_orders(n=1000, num_customers=220):
    path = os.path.join(RAW_DIR, "orders.csv")

    product_names = [p[1] for p in PRODUCTS]
    product_prices = {p[1]: p[3] for p in PRODUCTS}

    rows = []
    for i in range(1, n + 1):
        oid = f"O{i:05d}"
        cid = f"C{random.randint(1, num_customers):04d}"
        product = random.choice(product_names)
        base_price = product_prices[product]

        # Amount: sometimes missing, sometimes varied
        if random.random() < 0.08:
            amount = ""  # missing
        else:
            qty = random.randint(1, 5)
            amount = round(base_price * qty * random.uniform(0.9, 1.1), 2)

        date_str, _ = random_date(2022, 2025)
        status = random.choice(RAW_STATUSES)

        rows.append([oid, cid, product, amount, date_str, status])

    # Inject a few rows with null customer_id
    for _ in range(5):
        rows.append([f"O{n + 1:05d}", "", random.choice(product_names),
                      round(random.uniform(10, 200), 2),
                      random_date()[0], random.choice(RAW_STATUSES)])
        n += 1

    # Inject rows where BOTH order_id and customer_id are null
    for _ in range(3):
        rows.append(["", "", random.choice(product_names), "",
                      random_date()[0], random.choice(RAW_STATUSES)])

    random.shuffle(rows)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "customer_id", "product", "amount",
                          "order_date", "status"])
        writer.writerows(rows)

    print(f"✔ orders.csv    — {len(rows)} rows → {path}")


# ─── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  DATA GENERATOR — Creating raw CSV datasets")
    print("=" * 60)
    write_products()
    write_customers()
    write_orders()
    print("=" * 60)
    print("  Done! Files saved to data/raw/")
    print("=" * 60)

# DataMine Analytics

A complete data pipeline and analytics dashboard: generate dirty data → clean with Pandas → analyze → serve via FastAPI → visualize in React.

![Stack](https://img.shields.io/badge/Python-3.10+-blue) ![Stack](https://img.shields.io/badge/FastAPI-0.100+-green) ![Stack](https://img.shields.io/badge/React-18+-61DAFB)

---

## Project Structure

```
multiplier_dataMine/
├── data/
│   ├── raw/              # Generated dirty CSVs
│   ├── processed/        # Cleaned CSVs
│   └── analysis/         # Aggregated outputs
├── backend/
│   └── main.py           # FastAPI backend
├── frontend/             # React + Chart.js dashboard
├── generate_data.py      # Step 1: Generate sample data
├── clean_data.py         # Step 2: Clean data
├── analyze.py            # Step 3: Analyze data
├── requirements.txt
└── README.md
```

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 16+
- pip

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate Sample Data

```bash
python generate_data.py
```

Creates 3 CSV files in `data/raw/` with intentional data quality issues (duplicates, missing values, inconsistent formats).

### 3. Clean Data

```bash
python clean_data.py
```

Reads raw CSVs → applies cleaning transformations → outputs to `data/processed/`. Prints a summary report.

### 4. Run Analysis

```bash
python analyze.py
```

Merges cleaned datasets, generates aggregated outputs in `data/analysis/`:
- `monthly_revenue.csv`
- `top_customers.csv`
- `category_performance.csv`
- `regional_analysis.csv`
- `churned_customers.csv`

### 5. Start Backend

```bash
cd backend
uvicorn main:app --reload
```

API runs at `http://localhost:8000`. Endpoints:

| Endpoint | Description |
|---|---|
| `GET /health` | Health check |
| `GET /api/revenue` | Monthly revenue |
| `GET /api/top-customers` | Top 10 customers |
| `GET /api/categories` | Category performance |
| `GET /api/regions` | Regional analysis |

### 6. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard opens at `http://localhost:5173`.

---

## Dashboard Features

- 📈 **Revenue Trend** — Interactive line chart with monthly revenue
- 🏆 **Top Customers** — Ranked table of highest-spending customers
- 📊 **Category Performance** — Bar chart with revenue by product category
- 🌍 **Regional Summary** — Table with per-region metrics and visual bars

Dark theme with glassmorphism design, loading spinners, and error retry states.

---

## Data Pipeline

```
generate_data.py → data/raw/*.csv
                        ↓
clean_data.py    → data/processed/*.csv
                        ↓
analyze.py       → data/analysis/*.csv
                        ↓
backend/main.py  → JSON API
                        ↓
frontend/        → React Dashboard
```

---

## License

MIT

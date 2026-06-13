# Data Insights Hub

A production-ready data analytics web application built with Python and Streamlit. Upload any CSV or Excel dataset and instantly get interactive dashboards, automated quality checks, eight chart types, KPI cards with growth indicators, outlier detection, and a structured natural-language Q&A engine — no configuration required.

---

## Project Overview

**Data Insights Hub** transforms raw tabular data into actionable business intelligence through a clean, intuitive web interface. It is designed for data analysts, business intelligence professionals, and developers who need fast, structured exploratory data analysis (EDA) without complex tooling or infrastructure.

The application separates all business logic (analytics, processing, reporting) from UI rendering components, follows professional Python coding standards, and produces branded PDF reports ready for stakeholder distribution.

---

## Features

| Feature | Description |
|---|---|
| **File Upload** | CSV and Excel (.xlsx / .xls) with automatic type inference |
| **Sample Dataset** | Built-in 120-row retail sales dataset for instant exploration |
| **Data Preview** | Full-text search, sortable columns, row pagination, per-page CSV export |
| **Data Quality Report** | Quality score, missing values, duplicates, column schema, outlier detection (IQR), and statistical summaries |
| **KPI Dashboard** | Total sales, orders, profit, best product, top category — with period-over-period growth indicators and trend arrows |
| **8 Visualisations** | Sales Trend, Product Sales Bar, Category Pie, Monthly Revenue, Correlation Heatmap, Distribution Histogram, Scatter Plot (OLS trendline), Regional Map |
| **Ask Your Data** | Plain-English Q&A returning structured **Key Finding · Supporting Metrics · Business Insight** cards |
| **PDF Export** | Branded multi-page analytics report with statistics, quality analysis, outlier summary, and distributions |
| **CSV Export** | Filtered dataset downloaded directly from the sidebar |
| **Dynamic Filters** | Date range, category multi-select, numeric range sliders — applied globally across all pages |

---

## Installation

### Prerequisites

- Python 3.9 or higher
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/data-insights-hub.git
cd data-insights-hub

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the application
streamlit run app.py
```

The app opens at `http://localhost:8501` by default.

> **Quick start:** click **Load Sample Dataset** on the Home page to explore all features immediately with the built-in 120-row retail dataset.

---

## Folder Structure

```
data-insights-hub/
│
├── app.py                          # Entry point — session state, sidebar, page router
│
├── components/                     # UI components (one file per feature area)
│   ├── __init__.py
│   ├── ask_data.py                 # Structured Q&A interface (Key Finding / Metrics / Insight)
│   ├── charts.py                   # All eight interactive chart types
│   ├── data_loader.py              # File upload widget and sample data loader
│   ├── data_preview.py             # Searchable, paginated data table
│   ├── data_quality.py             # Quality score, missing values, outliers, schema, stats
│   ├── filters.py                  # Global sidebar filter panel
│   └── kpi_cards.py                # KPI metrics with growth indicators and insights panel
│
├── utils/                          # Business logic — stateless, UI-free functions
│   ├── __init__.py
│   ├── analytics.py                # Q&A engine, outlier detection, trend analysis, IQR
│   ├── data_processor.py           # Loading, cleaning, filtering, quality scoring
│   ├── report_generator.py         # PDF (fpdf2) and plain-text report builders
│   └── styles.py                   # Global CSS tokens, page_header(), footer()
│
├── sample_data/
│   └── sample_dataset.csv          # 120-row, 15-column retail sales dataset (2024)
│
├── assets/                         # Static assets (logos, icons, custom CSS overrides)
│
├── .streamlit/
│   └── config.toml                 # Streamlit server and theme configuration
│
├── requirements.txt                # Pinned Python dependencies
└── README.md
```

---

## Technologies Used

| Library | Version | Purpose |
|---|---|---|
| [Streamlit](https://streamlit.io) | 1.32.0 | Web application framework |
| [Pandas](https://pandas.pydata.org) | 2.2.1 | Data loading, cleaning, transformation |
| [NumPy](https://numpy.org) | 1.26.4 | Numerical operations and array processing |
| [Plotly](https://plotly.com/python/) | 5.20.0 | Interactive charts and visualisations |
| [SciPy](https://scipy.org) | 1.13.0 | Statistical functions and IQR outlier detection |
| [statsmodels](https://www.statsmodels.org) | 0.14.2 | OLS regression trendlines in scatter plots |
| [fpdf2](https://py-pdf.github.io/fpdf2/) | 2.7.9 | Branded PDF report generation |
| [openpyxl](https://openpyxl.readthedocs.io) | 3.1.2 | Excel file reading (.xlsx) |
| [xlrd](https://xlrd.readthedocs.io) | 2.0.1 | Legacy Excel file reading (.xls) |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                        app.py                           │
│   Session state · Sidebar navigation · Page router      │
└──────────────────────┬──────────────────────────────────┘
                       │ imports
          ┌────────────┴────────────┐
          ▼                         ▼
   components/                  utils/
   (UI rendering)               (business logic)
   ask_data        ◄──────────  analytics.py
   charts          ◄──────────  data_processor.py
   data_quality    ◄──────────  styles.py
   data_preview    ◄──────────  report_generator.py
   data_loader
   filters
   kpi_cards
```

All business logic lives in `utils/` (no Streamlit imports). All UI components live in `components/` (no raw computation). This separation makes every module independently testable.

---

## Sample Dataset

The built-in `sample_data/sample_dataset.csv` contains **120 rows × 15 columns** of synthetic retail sales data spanning January–December 2024:

| Column | Type | Description |
|---|---|---|
| Order_ID | Integer | Unique order identifier |
| Date | Date | Order date |
| Product | String | Product name |
| Category | String | Product category (Electronics, Furniture, etc.) |
| Sub_Category | String | Product sub-category |
| Region | String | Sales region (North, South, East, West) |
| State | String | US state |
| Salesperson | String | Sales representative name |
| Units_Sold | Integer | Number of units per order |
| Unit_Price | Float | Price per unit (USD) |
| Sales | Float | Total order revenue |
| Cost | Float | Total order cost |
| Profit | Float | Gross profit |
| Discount | Float | Discount rate applied (0–1) |
| Customer_Rating | Float | Customer satisfaction score (1–5) |

---

## Future Enhancements

- **Forecasting** — ARIMA / Prophet time-series forecasting with confidence intervals
- **Database Connectivity** — direct connections to PostgreSQL, MySQL, and BigQuery
- **Scheduled Reports** — automated email delivery of weekly analytics summaries
- **Multi-Dataset Comparison** — side-by-side EDA of two uploaded datasets
- **Custom Branding** — configurable colour themes and logo upload
- **Clustering** — K-Means segmentation overlay on scatter and regional charts
- **Cohort Analysis** — retention and repeat-purchase cohort matrices
- **Role-Based Export** — manager vs. analyst views with different metric depths

---

## Resume / Portfolio Description

> **Data Insights Hub** | Python · Streamlit · Pandas · Plotly · SciPy · statsmodels
>
> Designed and developed a production-ready data analytics web application enabling end-to-end exploratory data analysis through a browser interface. Key capabilities include: CSV/Excel ingestion with automatic type inference; automated data quality reporting covering missing values, duplicates, schema analysis, and IQR-based outlier detection with actionable recommendations; eight interactive chart types including OLS regression trendlines; KPI dashboards with period-over-period growth indicators; a structured natural-language Q&A engine returning Key Finding, Supporting Metrics, and Business Insight cards; and branded PDF report generation. Built with a clean modular architecture separating UI components from stateless business logic, following professional Python coding standards with full type annotations.

---

## License

This project is released for portfolio and educational purposes. Feel free to fork, adapt, and extend.

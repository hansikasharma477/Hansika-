# AI Data Analyst Assistant

A professional, production-ready data analytics web application built with Python and Streamlit. Upload any CSV or Excel dataset and instantly get interactive dashboards, automated quality checks, seven chart types, KPI cards, and a natural-language Q&A engine — all without writing a single line of code.

---

## Project Overview

AI Data Analyst Assistant turns raw tabular data into actionable insights through an intuitive web interface. It is designed for data analysts, business users, and developers who need fast exploratory data analysis (EDA) without complex tooling.

---

## Features

| Feature | Description |
|---|---|
| File Upload | Supports CSV and Excel (.xlsx / .xls) |
| Data Preview | Scrollable table with adjustable row count |
| Data Quality Report | Missing values, duplicates, column schema, memory usage |
| Dynamic Filters | Category multi-select + numeric range sliders |
| KPI Dashboard | Sum, average, min, max per column; top-N category breakdown |
| 7 Visualizations | Bar, Line, Pie, Histogram, Scatter, Heatmap, Correlation Matrix |
| Ask Your Data | Natural-language Q&A powered by a rule-based analytics engine |
| Export | Download filtered data as CSV or a full text analytics report |
| Sample Dataset | Built-in retail sales dataset for instant exploration |

---

## Installation Steps

### Prerequisites

- Python 3.9 or higher
- pip

### Steps

```bash
# 1. Clone the repository
git clone <repository-url>
cd ai-data-analyst-assistant

# 2. (Optional) Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
streamlit run app.py
```

The app will open at `http://localhost:8501` by default.

---

## Project Structure

```
ai-data-analyst-assistant/
│
├── app.py                          # Main entry point and page router
│
├── components/                     # UI components (one per feature area)
│   ├── __init__.py
│   ├── ask_data.py                 # Natural-language Q&A interface
│   ├── charts.py                   # All seven chart types
│   ├── data_loader.py              # File upload and preview
│   ├── data_quality.py             # Missing values and schema report
│   ├── filters.py                  # Sidebar filter panel
│   └── kpi_cards.py                # KPI metrics and top-N analysis
│
├── utils/                          # Business logic (stateless functions)
│   ├── __init__.py
│   ├── analytics.py                # Outlier detection, Q&A engine, trend analysis
│   ├── data_processor.py           # Loading, cleaning, filtering, stats
│   └── report_generator.py         # Text report builder
│
├── sample_data/
│   └── sample_dataset.csv          # 60-row retail sales sample dataset
│
├── assets/                         # Static assets (logos, custom CSS if needed)
│
├── .streamlit/
│   └── config.toml                 # Streamlit server configuration
│
├── requirements.txt
└── README.md
```

---

## Technologies Used

| Library | Version | Purpose |
|---|---|---|
| Streamlit | 1.32.0 | Web application framework |
| Pandas | 2.2.1 | Data loading, cleaning, transformation |
| NumPy | 1.26.4 | Numerical operations and statistics |
| Plotly | 5.20.0 | Interactive charts and visualizations |
| openpyxl | 3.1.2 | Excel file reading (.xlsx) |
| xlrd | 2.0.1 | Legacy Excel file reading (.xls) |
| SciPy | 1.13.0 | Statistical functions |

---

## Screenshots

> _Add screenshots of the Dashboard, Visualizations, and Ask Your Data sections here after running the app._

---

## Future Enhancements

- **AI-Powered Q&A** — integrate an LLM for free-form natural language queries
- **Database Connectivity** — direct connections to PostgreSQL, MySQL, and BigQuery
- **Scheduled Reports** — automated email delivery of analytics summaries
- **Multi-file Comparison** — side-by-side analysis of two datasets
- **Custom Themes** — light / dark mode with branding configuration
- **Advanced ML** — clustering, anomaly detection, and forecasting modules

---

## Resume Description

> **AI Data Analyst Assistant** | Python, Streamlit, Pandas, Plotly
>
> Designed and developed a full-featured, production-ready data analytics web application using Python and Streamlit. The application enables end-to-end exploratory data analysis (EDA) through an intuitive browser interface — including CSV/Excel ingestion, automated data quality reporting (missing values, duplicates, schema inference), seven interactive chart types (bar, line, pie, histogram, scatter, heatmap, correlation matrix), KPI dashboards with dynamic filtering, outlier detection using the IQR method, and a natural-language question-answering engine. Built with a clean modular architecture separating UI components from business logic, following professional coding standards. Delivered as a fully standalone application with zero required configuration.

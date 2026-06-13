# Data Insights Hub

A production-ready data analytics web application built with Python and Streamlit. Upload any CSV or Excel dataset to get interactive dashboards, data quality reports, 8 chart types, KPI cards with growth indicators, outlier detection, and structured natural-language Q&A.

## Run & Operate

- `streamlit run app.py --server.port 5000` — starts the Streamlit app on port 5000

## Stack

- Python 3.11, Streamlit 1.32
- Pandas 2.2.1, NumPy 1.26.4, Plotly 5.20
- SciPy 1.13, statsmodels 0.14.2, fpdf2 2.7.9
- openpyxl 3.1.2, xlrd 2.0.1

## Where things live

- `app.py` — entry point: session state bootstrap, sidebar, page routing
- `components/` — one UI file per feature (ask_data, charts, data_quality, data_preview, data_loader, filters, kpi_cards)
- `utils/` — stateless business logic (analytics, data_processor, report_generator, styles)
- `sample_data/sample_dataset.csv` — 120-row, 15-column retail sales dataset (2024)
- `.streamlit/config.toml` — server and theme configuration

## Architecture decisions

- Business logic is fully separated from UI: `utils/` has zero Streamlit imports; `components/` has zero raw computation.
- `app.py` defines all helper functions (`_require_data`, `_sync_filters`, `_render_feature_overview`) before the page routing block — Python executes module-level code top-to-bottom.
- `utils/analytics.py` exports `_guess()` and `_match()` as semi-private helpers used by `kpi_cards.py` and `charts.py`; they are intentionally accessible.
- PDF export uses fpdf2 `FPDF` class with a graceful fallback to `.txt` if PDF generation fails.
- OLS trendline in scatter chart requires `statsmodels` (installed); it is toggled via a checkbox to avoid import errors in environments without statsmodels.

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- `streamlit run app.py` must use `--server.port 5000` in this environment.
- statsmodels 0.14.2 and patsy must both be installed for `trendline="ols"` in Plotly Express.
- All helper functions in `app.py` must be defined before the `if "Home" in page:` routing block.

"""
AI Data Analyst Assistant
A professional data analytics web application built with Streamlit.
Supports CSV and Excel uploads with interactive visualizations,
automated data quality checks, KPI dashboards, and natural-language Q&A.
"""

import streamlit as st
import pandas as pd

# ── Page configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Component imports ─────────────────────────────────────────────────────────
from components.data_loader import render_uploader, render_data_preview
from components.data_quality import render_quality_report
from components.kpi_cards import render_kpi_section
from components.charts import render_charts
from components.filters import render_filters
from components.ask_data import render_ask_data
from utils.data_processor import convert_df_to_csv
from utils.report_generator import generate_report


# ── Session state initialisation ─────────────────────────────────────────────
if "df_raw" not in st.session_state:
    st.session_state["df_raw"] = pd.DataFrame()
if "df_filtered" not in st.session_state:
    st.session_state["df_filtered"] = pd.DataFrame()
if "loaded_filename" not in st.session_state:
    st.session_state["loaded_filename"] = "dataset"


# ── Sidebar navigation ────────────────────────────────────────────────────────
with st.sidebar:
    st.title("📊 Data Analyst")
    st.caption("Professional Analytics Suite")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        [
            "🏠  Home",
            "📂  Data Preview",
            "🔍  Data Quality",
            "📈  KPI Dashboard",
            "📊  Visualizations",
            "💬  Ask Your Data",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")

    # ── Export controls (shown only when data is loaded) ─────────────────────
    if not st.session_state["df_filtered"].empty:
        st.subheader("Export")

        csv_bytes = convert_df_to_csv(st.session_state["df_filtered"])
        st.download_button(
            label="⬇ Download Filtered CSV",
            data=csv_bytes,
            file_name="filtered_data.csv",
            mime="text/csv",
            use_container_width=True,
        )

        report_bytes = generate_report(
            st.session_state["df_filtered"],
            filename=st.session_state.get("loaded_filename", "dataset"),
        )
        st.download_button(
            label="📄 Download Analytics Report",
            data=report_bytes,
            file_name="analytics_report.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.markdown("---")
    st.caption("AI Data Analyst Assistant v1.0")


# ── Helper — require data guard ──────────────────────────────────────────────
def _require_data() -> bool:
    """Return True if data is loaded; otherwise show an info prompt."""
    if st.session_state["df_filtered"].empty:
        st.info(
            "No dataset loaded yet. Go to **🏠 Home** to upload a file "
            "or load the sample dataset."
        )
        return False
    return True


# ── Page: Home ────────────────────────────────────────────────────────────────
if "Home" in page:
    st.title("📊 AI Data Analyst Assistant")
    st.write(
        "Upload a CSV or Excel file to begin your analysis. "
        "Once loaded, use the sidebar to navigate through data previews, "
        "quality checks, KPI dashboards, charts, and natural-language Q&A."
    )

    df_new = render_uploader()

    if not df_new.empty:
        st.session_state["df_raw"] = df_new

    # Apply sidebar filters whenever raw data is available
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])
        render_data_preview(st.session_state["df_filtered"])
    elif not st.session_state["df_filtered"].empty:
        # Filters already applied in a previous run — still show sidebar
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])
    else:
        # Empty state — apply filters to keep sidebar consistent
        render_filters(pd.DataFrame())

    # ── Feature overview cards ────────────────────────────────────────────────
    if st.session_state["df_filtered"].empty:
        st.markdown("---")
        st.subheader("What you can do")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("#### 🔍 Data Quality")
            st.write("Detect missing values, duplicates, and column types at a glance.")
            st.markdown("#### 💬 Ask Your Data")
            st.write("Ask plain-English questions — get instant data-driven answers.")
        with c2:
            st.markdown("#### 📈 KPI Dashboard")
            st.write("View sums, averages, min/max, and top-performing categories.")
            st.markdown("#### ⬇ Export")
            st.write("Download filtered data as CSV or a full analytics report.")
        with c3:
            st.markdown("#### 📊 7 Chart Types")
            st.write(
                "Bar, Line, Pie, Histogram, Scatter, Heatmap, and Correlation Matrix."
            )
            st.markdown("#### 🎛 Dynamic Filters")
            st.write("Filter by any category or numeric range without touching the data.")


# ── Page: Data Preview ────────────────────────────────────────────────────────
elif "Data Preview" in page:
    st.title("📂 Data Preview")
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])
    if _require_data():
        render_data_preview(st.session_state["df_filtered"])


# ── Page: Data Quality ────────────────────────────────────────────────────────
elif "Data Quality" in page:
    st.title("🔍 Data Quality Report")
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])
    if _require_data():
        render_quality_report(st.session_state["df_filtered"])


# ── Page: KPI Dashboard ───────────────────────────────────────────────────────
elif "KPI" in page:
    st.title("📈 KPI Dashboard")
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])
    if _require_data():
        render_kpi_section(st.session_state["df_filtered"])


# ── Page: Visualizations ──────────────────────────────────────────────────────
elif "Visualizations" in page:
    st.title("📊 Visualizations")
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])
    if _require_data():
        render_charts(st.session_state["df_filtered"])


# ── Page: Ask Your Data ───────────────────────────────────────────────────────
elif "Ask" in page:
    st.title("💬 Ask Your Data")
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])
    if _require_data():
        render_ask_data(st.session_state["df_filtered"])

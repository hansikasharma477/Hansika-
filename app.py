"""
Data Insights Hub
A portfolio-grade data analytics web application built with Python and Streamlit.
"""

import streamlit as st
import pandas as pd

# ── Page config — must be first Streamlit call ────────────────────────────────
st.set_page_config(
    page_title="Data Insights Hub",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global styles ─────────────────────────────────────────────────────────────
from utils.styles import inject_styles, page_header, footer
inject_styles()

# ── Component imports ─────────────────────────────────────────────────────────
from components.data_loader   import render_uploader
from components.data_preview  import render_data_preview
from components.data_quality  import render_quality_report
from components.kpi_cards     import render_kpi_section
from components.charts        import render_charts
from components.filters       import render_filters
from components.ask_data      import render_ask_data
from utils.data_processor     import convert_df_to_csv
from utils.report_generator   import generate_pdf_report, generate_report


# ── Session state initialisation ─────────────────────────────────────────────
for key, val in [
    ("df_raw",          pd.DataFrame()),
    ("df_filtered",     pd.DataFrame()),
    ("loaded_filename", "dataset"),
    ("qa_history",      []),
    ("last_chip",       ""),
]:
    if key not in st.session_state:
        st.session_state[key] = val


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div style="text-align:center;padding:8px 0 4px">'
        '  <div style="font-size:1.7rem">📊</div>'
        '  <div style="font-size:1.15rem;font-weight:800;letter-spacing:0.02em">'
        '    Data Insights Hub</div>'
        '  <div style="font-size:0.75rem;opacity:0.65;margin-top:2px">'
        '    Professional Analytics Suite</div>'
        '</div>',
        unsafe_allow_html=True,
    )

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

    # ── Export section ────────────────────────────────────────────────────────
    if not st.session_state["df_filtered"].empty:
        st.markdown(
            '<div style="font-size:0.78rem;font-weight:700;'
            'text-transform:uppercase;letter-spacing:0.06em;'
            'opacity:0.7;margin-bottom:8px">Export</div>',
            unsafe_allow_html=True,
        )

        # CSV export
        csv_bytes = convert_df_to_csv(st.session_state["df_filtered"])
        st.download_button(
            "⬇ Filtered Data (CSV)",
            data=csv_bytes,
            file_name="filtered_data.csv",
            mime="text/csv",
            use_container_width=True,
        )

        # PDF report
        try:
            pdf_bytes = generate_pdf_report(
                st.session_state["df_filtered"],
                filename=st.session_state.get("loaded_filename", "dataset"),
            )
            st.download_button(
                "📄 Analytics Report (PDF)",
                data=pdf_bytes,
                file_name="analytics_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception:
            # Fallback to text report
            txt_bytes = generate_report(
                st.session_state["df_filtered"],
                filename=st.session_state.get("loaded_filename", "dataset"),
            )
            st.download_button(
                "📄 Analytics Report (TXT)",
                data=txt_bytes,
                file_name="analytics_report.txt",
                mime="text/plain",
                use_container_width=True,
            )

        st.markdown("---")
        rows = len(st.session_state["df_filtered"])
        orig = len(st.session_state["df_raw"])
        st.markdown(
            f'<div style="font-size:0.78rem;opacity:0.75;text-align:center">'
            f'{rows:,} / {orig:,} rows loaded</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown(
        '<div style="font-size:0.7rem;opacity:0.55;text-align:center">'
        'Data Insights Hub v2.0</div>',
        unsafe_allow_html=True,
    )


# ── Helper ─────────────────────────────────────────────────────────────────────
def _require_data() -> bool:
    if st.session_state["df_filtered"].empty:
        st.markdown(
            '<div class="section-card" style="text-align:center;padding:48px">'
            '  <div style="font-size:3rem">📂</div>'
            '  <div style="font-size:1.2rem;font-weight:600;color:#1E3A5F;margin:12px 0 8px">'
            '    No Dataset Loaded</div>'
            '  <div style="color:#5A6474">Go to <strong>🏠 Home</strong> and click '
            '  <strong>Load Sample Dataset</strong> or upload your own file.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        return False
    return True


def _sync_filters():
    """Re-apply sidebar filters whenever raw data exists."""
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])


# ── Page: Home ────────────────────────────────────────────────────────────────
if "Home" in page:
    page_header(
        "Data Insights Hub",
        "Upload your dataset and explore interactive dashboards, "
        "automated quality reports, and natural-language analytics.",
    )

    df_new = render_uploader()
    if not df_new.empty:
        st.session_state["df_raw"] = df_new

    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])

        st.markdown("---")
        st.subheader("Quick Preview")
        df_show = st.session_state["df_filtered"]
        st.dataframe(df_show.head(8), use_container_width=True, hide_index=True)
        st.caption(f"{df_show.shape[0]:,} rows × {df_show.shape[1]} columns — use the sidebar to navigate sections.")
    else:
        render_filters(pd.DataFrame())

        # Feature cards
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("What you can explore")
        cards_html = """
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:8px">
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">🔍</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">Data Quality</div>
            <div style="font-size:0.88rem;color:#5A6474">Missing values, duplicates, column types &amp; quality score.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">📈</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">KPI Dashboard</div>
            <div style="font-size:0.88rem;color:#5A6474">Total sales, orders, best product &amp; top category cards.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">📊</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">8 Chart Types</div>
            <div style="font-size:0.88rem;color:#5A6474">Sales trend, bar, pie, heatmap, scatter &amp; more.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">💬</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">Ask Your Data</div>
            <div style="font-size:0.88rem;color:#5A6474">Plain-English questions → instant data-driven answers.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">🔎</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">Search &amp; Filter</div>
            <div style="font-size:0.88rem;color:#5A6474">Live search, column sorting and row pagination.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">📄</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">PDF Export</div>
            <div style="font-size:0.88rem;color:#5A6474">Download a branded multi-page analytics report as PDF.</div>
          </div>
        </div>
        """
        st.markdown(cards_html, unsafe_allow_html=True)

    footer()


# ── Page: Data Preview ────────────────────────────────────────────────────────
elif "Data Preview" in page:
    page_header("Data Preview", "Search, sort and paginate your dataset.")
    _sync_filters()
    if _require_data():
        render_data_preview(st.session_state["df_filtered"])
    footer()


# ── Page: Data Quality ────────────────────────────────────────────────────────
elif "Data Quality" in page:
    page_header(
        "Data Quality Report",
        "Missing values · Duplicate records · Column types · Quality score",
    )
    _sync_filters()
    if _require_data():
        render_quality_report(st.session_state["df_filtered"])
    footer()


# ── Page: KPI Dashboard ───────────────────────────────────────────────────────
elif "KPI" in page:
    page_header(
        "KPI Dashboard",
        "Total Sales · Total Orders · Avg Sale · Best Product · Top Category",
    )
    _sync_filters()
    if _require_data():
        render_kpi_section(st.session_state["df_filtered"])
    footer()


# ── Page: Visualizations ──────────────────────────────────────────────────────
elif "Visualizations" in page:
    page_header(
        "Visualizations",
        "Sales Trend · Product Sales · Category Pie · Monthly Revenue · Correlation · More",
    )
    _sync_filters()
    if _require_data():
        render_charts(st.session_state["df_filtered"])
    footer()


# ── Page: Ask Your Data ───────────────────────────────────────────────────────
elif "Ask" in page:
    page_header(
        "Ask Your Data",
        "Type a question in plain English and get instant analytical insights.",
    )
    _sync_filters()
    if _require_data():
        render_ask_data(st.session_state["df_filtered"])
    footer()

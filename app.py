"""
Data Insights Hub
Professional data analytics web application.
"""

import streamlit as st
import pandas as pd

# ── Page configuration — must be the first Streamlit call ─────────────────────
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


# ── Session state bootstrap ───────────────────────────────────────────────────
_DEFAULTS = {
    "df_raw":          pd.DataFrame(),
    "df_filtered":     pd.DataFrame(),
    "loaded_filename": "dataset",
    "qa_history":      [],
    "last_chip":       "",
}
for key, val in _DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ── Helper functions (defined before any page routing uses them) ──────────────

def _require_data() -> bool:
    """Return True if filtered data is loaded; otherwise render a prompt."""
    if st.session_state["df_filtered"].empty:
        st.markdown(
            '<div class="section-card" style="text-align:center;padding:52px 24px">'
            '  <div style="font-size:3.2rem;margin-bottom:12px">📂</div>'
            '  <div style="font-size:1.2rem;font-weight:600;color:#1E3A5F;margin-bottom:8px">'
            '    No Dataset Loaded</div>'
            '  <div style="color:#5A6474;max-width:380px;margin:0 auto">'
            '    Navigate to <strong>🏠 Home</strong> and click '
            '    <strong>Load Sample Dataset</strong>, or upload your own CSV/Excel file.'
            '  </div>'
            '</div>',
            unsafe_allow_html=True,
        )
        return False
    return True


def _sync_filters() -> None:
    """Re-apply sidebar filters whenever raw data is available."""
    if not st.session_state["df_raw"].empty:
        st.session_state["df_filtered"] = render_filters(st.session_state["df_raw"])


def _render_feature_overview() -> None:
    """Render the capability grid shown on Home before any dataset is loaded."""
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Platform Capabilities")
    st.markdown(
        """
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:8px">
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">🔍</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">Data Quality</div>
            <div style="font-size:0.87rem;color:#5A6474">Quality score, missing values,
            duplicates, outlier detection &amp; schema analysis.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">📈</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">KPI Dashboard</div>
            <div style="font-size:0.87rem;color:#5A6474">Total sales, orders, profit,
            best product &amp; top category with growth indicators.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">📊</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">8 Chart Types</div>
            <div style="font-size:0.87rem;color:#5A6474">Sales trend, product bar, category
            pie, monthly revenue, correlation, histogram, scatter &amp; regional.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">💬</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">Ask Your Data</div>
            <div style="font-size:0.87rem;color:#5A6474">Plain-English Q&amp;A with
            Key Finding · Supporting Metrics · Business Insight cards.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">🔎</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">Data Preview</div>
            <div style="font-size:0.87rem;color:#5A6474">Full-text search, column sorting,
            row pagination &amp; per-page CSV export.</div>
          </div>
          <div class="section-card" style="text-align:center">
            <div style="font-size:2rem">📄</div>
            <div style="font-weight:700;margin:8px 0 4px;color:#1E3A5F">PDF Export</div>
            <div style="font-size:0.87rem;color:#5A6474">Branded multi-page analytics report
            with stats, quality, outliers &amp; distributions.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div style="text-align:center;padding:10px 0 6px">'
        '  <div style="font-size:1.9rem">📊</div>'
        '  <div style="font-size:1.1rem;font-weight:800;letter-spacing:0.02em">'
        '    Data Insights Hub</div>'
        '  <div style="font-size:0.72rem;opacity:0.6;margin-top:2px">'
        '    Analytics &amp; Reporting Platform</div>'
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

    # ── Export panel (visible only when data is loaded) ───────────────────────
    if not st.session_state["df_filtered"].empty:
        st.markdown(
            '<div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;'
            'letter-spacing:0.07em;opacity:0.65;margin-bottom:8px">Export</div>',
            unsafe_allow_html=True,
        )

        csv_bytes = convert_df_to_csv(st.session_state["df_filtered"])
        st.download_button(
            "⬇ Filtered Data (CSV)",
            data=csv_bytes,
            file_name="filtered_data.csv",
            mime="text/csv",
            use_container_width=True,
        )

        try:
            pdf_bytes = generate_pdf_report(
                st.session_state["df_filtered"],
                filename=st.session_state.get("loaded_filename", "dataset"),
            )
            st.download_button(
                "📄 Analytics Report (PDF)",
                data=pdf_bytes,
                file_name="data_insights_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception:
            txt_bytes = generate_report(
                st.session_state["df_filtered"],
                filename=st.session_state.get("loaded_filename", "dataset"),
            )
            st.download_button(
                "📄 Analytics Report (TXT)",
                data=txt_bytes,
                file_name="data_insights_report.txt",
                mime="text/plain",
                use_container_width=True,
            )

        st.markdown("---")
        total = len(st.session_state["df_raw"])
        shown = len(st.session_state["df_filtered"])
        st.markdown(
            f'<div style="font-size:0.72rem;opacity:0.65;text-align:center">'
            f'{shown:,} / {total:,} rows displayed</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown(
        '<div style="font-size:0.68rem;opacity:0.5;text-align:center">'
        'Data Insights Hub v2.1</div>',
        unsafe_allow_html=True,
    )


# ── Page routing ──────────────────────────────────────────────────────────────

if "Home" in page:
    page_header(
        "Data Insights Hub",
        "Upload a CSV or Excel file — or load the sample dataset — to begin your analysis.",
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
        st.caption(
            f"{df_show.shape[0]:,} rows × {df_show.shape[1]} columns loaded — "
            "use the sidebar to navigate to dashboards, charts, and Q&A."
        )
    else:
        render_filters(pd.DataFrame())
        _render_feature_overview()

    footer()

elif "Data Preview" in page:
    page_header("Data Preview", "Search · Sort · Paginate · Export")
    _sync_filters()
    if _require_data():
        render_data_preview(st.session_state["df_filtered"])
    footer()

elif "Data Quality" in page:
    page_header(
        "Data Quality Report",
        "Quality score · Missing values · Duplicates · Schema · Outliers · Statistics",
    )
    _sync_filters()
    if _require_data():
        render_quality_report(st.session_state["df_filtered"])
    footer()

elif "KPI" in page:
    page_header(
        "KPI Dashboard",
        "Total Sales · Orders · Profit · Best Product · Top Category · Growth Indicators",
    )
    _sync_filters()
    if _require_data():
        render_kpi_section(st.session_state["df_filtered"])
    footer()

elif "Visualizations" in page:
    page_header(
        "Visualizations",
        "Sales Trend · Product Sales · Category Pie · Monthly Revenue · "
        "Correlation · Histogram · Scatter · Regional",
    )
    _sync_filters()
    if _require_data():
        render_charts(st.session_state["df_filtered"])
    footer()

elif "Ask" in page:
    page_header(
        "Ask Your Data",
        "Key Finding · Supporting Metrics · Business Insight — powered by your dataset",
    )
    _sync_filters()
    if _require_data():
        render_ask_data(st.session_state["df_filtered"])
    footer()

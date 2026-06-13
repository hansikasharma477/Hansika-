"""
Data preview component — search, sort, pagination, and CSV download.
"""

import streamlit as st
import pandas as pd
import math
from utils.data_processor import convert_df_to_csv


def render_data_preview(df: pd.DataFrame) -> None:
    """Render an interactive, searchable, sortable, paginated data table."""

    if df.empty:
        st.info("No dataset loaded. Go to **🏠 Home** to upload or load the sample data.")
        return

    # ── Header row with metrics ───────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Rows",       f"{df.shape[0]:,}")
    c2.metric("Total Columns",    df.shape[1])
    c3.metric("Numeric Columns",  len(df.select_dtypes(include="number").columns))
    c4.metric("Categorical Cols", len(df.select_dtypes(include=["object","category"]).columns))

    st.divider()

    # ── Controls row ─────────────────────────────────────────────────────────
    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([3, 2, 2, 1])

    with ctrl1:
        search_term = st.text_input(
            "🔍 Search",
            placeholder="Search across all columns…",
            key="preview_search",
        )
    with ctrl2:
        sort_col = st.selectbox(
            "Sort by", ["(none)"] + df.columns.tolist(), key="preview_sort_col"
        )
    with ctrl3:
        sort_order = st.radio(
            "Order", ["Ascending", "Descending"], horizontal=True, key="preview_sort_ord"
        )
    with ctrl4:
        page_size = st.selectbox("Rows/page", [10, 25, 50, 100], index=1, key="preview_pagesize")

    # ── Apply search ──────────────────────────────────────────────────────────
    display_df = df.copy()
    if search_term.strip():
        mask = pd.Series([False] * len(display_df))
        term = search_term.strip().lower()
        for col in display_df.columns:
            try:
                mask |= display_df[col].astype(str).str.lower().str.contains(term, na=False)
            except Exception:
                pass
        display_df = display_df[mask]

    # ── Apply sort ────────────────────────────────────────────────────────────
    if sort_col != "(none)":
        ascending = sort_order == "Ascending"
        display_df = display_df.sort_values(sort_col, ascending=ascending)

    # ── Pagination ────────────────────────────────────────────────────────────
    total_rows  = len(display_df)
    total_pages = max(1, math.ceil(total_rows / page_size))

    if total_rows == 0:
        st.warning(f"No records match the search term **'{search_term}'**.")
        return

    # Page selector
    page_cols = st.columns([3, 1])
    with page_cols[1]:
        page_num = st.number_input(
            f"Page (1–{total_pages})",
            min_value=1, max_value=total_pages, value=1, step=1,
            key="preview_page",
        )
    with page_cols[0]:
        start = (page_num - 1) * page_size
        end   = min(start + page_size, total_rows)
        st.caption(
            f"Showing **{start + 1}–{end}** of **{total_rows:,}** rows"
            + (f" (filtered from {df.shape[0]:,} total)" if total_rows < df.shape[0] else "")
        )

    page_df = display_df.iloc[start:end]
    st.dataframe(page_df, use_container_width=True, hide_index=True)

    # ── Download buttons ─────────────────────────────────────────────────────
    dl1, dl2, _ = st.columns([2, 2, 4])
    with dl1:
        st.download_button(
            "⬇ Download This Page (CSV)",
            data=convert_df_to_csv(page_df),
            file_name="page_data.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            "⬇ Download All Filtered (CSV)",
            data=convert_df_to_csv(display_df),
            file_name="filtered_data.csv",
            mime="text/csv",
            use_container_width=True,
        )

    # ── Column summary pills ─────────────────────────────────────────────────
    with st.expander("Column Summary", expanded=False):
        summary_rows = []
        for col in df.columns:
            summary_rows.append({
                "Column":   col,
                "Type":     str(df[col].dtype),
                "Non-Null": int(df[col].notna().sum()),
                "Null":     int(df[col].isnull().sum()),
                "Unique":   int(df[col].nunique()),
                "Sample":   str(df[col].dropna().iloc[0]) if df[col].notna().any() else "—",
            })
        st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

"""
KPI cards and summary metrics component.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from utils.analytics import top_n_by_column, detect_outliers_iqr


def render_kpi_section(df: pd.DataFrame) -> None:
    """Render KPI cards and high-level metrics."""

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not numeric_cols:
        st.info("No numeric columns found to compute KPIs.")
        return

    # ----- KPI selector --------------------------------------------------------
    st.subheader("Key Performance Indicators")
    selected_kpi_cols = st.multiselect(
        "Select numeric columns for KPIs",
        options=numeric_cols,
        default=numeric_cols[:4],
    )

    if not selected_kpi_cols:
        st.info("Select at least one numeric column above.")
        return

    # Render KPI cards in rows of 4
    chunk_size = 4
    for i in range(0, len(selected_kpi_cols), chunk_size):
        chunk = selected_kpi_cols[i : i + chunk_size]
        cols = st.columns(len(chunk))
        for col_widget, col_name in zip(cols, chunk):
            series = df[col_name].dropna()
            total = series.sum()
            avg = series.mean()
            col_widget.metric(
                label=col_name,
                value=f"{total:,.2f}",
                delta=f"avg {avg:,.2f}",
            )

    st.divider()

    # ----- Min / Max summary ---------------------------------------------------
    st.subheader("Min / Max Summary")
    summary_rows = []
    for col in numeric_cols:
        s = df[col].dropna()
        summary_rows.append(
            {
                "Column": col,
                "Min": round(s.min(), 4),
                "Max": round(s.max(), 4),
                "Mean": round(s.mean(), 4),
                "Median": round(s.median(), 4),
                "Std Dev": round(s.std(), 4),
            }
        )
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    st.divider()

    # ----- Top performing categories -------------------------------------------
    if cat_cols and numeric_cols:
        st.subheader("Top Performing Categories")

        tpc1, tpc2 = st.columns(2)
        with tpc1:
            group_col = st.selectbox("Group by (category)", options=cat_cols, key="kpi_cat")
        with tpc2:
            agg_col = st.selectbox("Aggregate (numeric)", options=numeric_cols, key="kpi_num")

        agg_func = st.radio("Aggregation", ["sum", "mean", "count"], horizontal=True)
        top_n = st.slider("Top N", min_value=3, max_value=20, value=10)

        top_df = top_n_by_column(df, group_col, agg_col, n=top_n, agg=agg_func)
        agg_col_name = f"{agg_func}_{agg_col}"

        fig = px.bar(
            top_df,
            x=agg_col_name,
            y=group_col,
            orientation="h",
            color=agg_col_name,
            color_continuous_scale="Blues",
            text=top_df[agg_col_name].apply(lambda v: f"{v:,.2f}"),
            title=f"Top {top_n} {group_col} by {agg_func.capitalize()} of {agg_col}",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            height=max(350, top_n * 35),
            yaxis=dict(autorange="reversed"),
            coloraxis_showscale=False,
            margin=dict(t=50, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

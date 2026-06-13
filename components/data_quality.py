"""
Data quality report component — missing values, duplicates, dtypes.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_processor import get_data_quality_report, get_descriptive_stats


def render_quality_report(df: pd.DataFrame) -> None:
    """Render a comprehensive data quality section."""

    quality = get_data_quality_report(df)

    # ----- Top-level metrics ---------------------------------------------------
    st.subheader("Data Quality Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Cells", f"{quality['total_cells']:,}")
    c2.metric(
        "Missing Values",
        f"{quality['missing_cells']:,}",
        delta=f"{quality['missing_pct']}%",
        delta_color="inverse",
    )
    c3.metric(
        "Duplicate Rows",
        f"{quality['duplicate_rows']:,}",
        delta=f"{quality['duplicate_pct']}%",
        delta_color="inverse",
    )
    c4.metric("Memory", f"{quality['memory_usage_mb']} MB")

    st.divider()

    # ----- Column schema -------------------------------------------------------
    st.subheader("Column Schema")
    schema_rows = []
    for col in df.columns:
        schema_rows.append(
            {
                "Column": col,
                "Data Type": str(df[col].dtype),
                "Non-Null Count": int(df[col].notna().sum()),
                "Null Count": int(df[col].isnull().sum()),
                "Null %": f"{df[col].isnull().mean()*100:.1f}%",
                "Unique Values": int(df[col].nunique()),
                "Sample Value": str(df[col].dropna().iloc[0]) if df[col].notna().any() else "—",
            }
        )
    schema_df = pd.DataFrame(schema_rows)
    st.dataframe(schema_df, use_container_width=True, hide_index=True)

    st.divider()

    # ----- Missing values chart ------------------------------------------------
    missing_by_col = df.isnull().sum()
    missing_by_col = missing_by_col[missing_by_col > 0].sort_values(ascending=False)

    if not missing_by_col.empty:
        st.subheader("Missing Values by Column")
        fig = px.bar(
            x=missing_by_col.index,
            y=missing_by_col.values,
            labels={"x": "Column", "y": "Missing Count"},
            color=missing_by_col.values,
            color_continuous_scale="Reds",
            text=missing_by_col.values,
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            height=350,
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(t=20, b=40),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("No missing values detected across all columns.")

    st.divider()

    # ----- Descriptive statistics ----------------------------------------------
    desc = get_descriptive_stats(df)
    if not desc.empty:
        st.subheader("Descriptive Statistics")
        st.dataframe(desc, use_container_width=True)

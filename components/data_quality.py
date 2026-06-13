"""
Data quality report component — missing values, duplicates,
column types, and an overall quality score.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.data_processor import get_data_quality_report, get_descriptive_stats


def _quality_badge(score: int) -> str:
    if score >= 90:
        cls, label = "excellent", "Excellent"
    elif score >= 75:
        cls, label = "good", "Good"
    elif score >= 50:
        cls, label = "fair", "Fair"
    else:
        cls, label = "poor", "Needs Work"
    return (
        f'<div style="display:flex;align-items:center;gap:20px;margin-bottom:16px">'
        f'  <div class="quality-score {cls}">{score}</div>'
        f'  <div>'
        f'    <div style="font-size:1.3rem;font-weight:700;color:#1E3A5F">{label} Quality</div>'
        f'    <div style="color:#5A6474;font-size:0.88rem">Score out of 100 — based on missing values & duplicates</div>'
        f'  </div>'
        f'</div>'
    )


def render_quality_report(df: pd.DataFrame) -> None:
    quality = get_data_quality_report(df)

    # ── Quality score badge ──────────────────────────────────────────────────
    st.markdown(_quality_badge(quality["quality_score"]), unsafe_allow_html=True)

    # ── Top metrics ──────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Rows",       f"{quality['total_rows']:,}")
    c2.metric("Total Columns",    quality["total_columns"])
    c3.metric("Missing Values",   f"{quality['missing_cells']:,}",
              delta=f"{quality['missing_pct']}%", delta_color="inverse")
    c4.metric("Duplicate Rows",   f"{quality['duplicate_rows']:,}",
              delta=f"{quality['duplicate_pct']}%", delta_color="inverse")
    c5.metric("Memory",           f"{quality['memory_usage_mb']} MB")

    st.divider()

    # ── Tabs ─────────────────────────────────────────────────────────────────
    tab_missing, tab_dupes, tab_schema, tab_stats = st.tabs([
        "🔍 Missing Values",
        "♻️ Duplicate Records",
        "📋 Column Data Types",
        "📊 Descriptive Stats",
    ])

    # ── Missing values ────────────────────────────────────────────────────────
    with tab_missing:
        missing_series = df.isnull().sum()
        missing_series = missing_series[missing_series > 0].sort_values(ascending=False)

        if missing_series.empty:
            st.success("✅ No missing values detected across all columns.")
        else:
            col_l, col_r = st.columns([1, 1])
            with col_l:
                st.subheader(f"{len(missing_series)} columns with missing values")
                miss_df = pd.DataFrame({
                    "Column": missing_series.index,
                    "Missing Count": missing_series.values,
                    "Missing %": (missing_series.values / len(df) * 100).round(2),
                    "Non-Null Count": (len(df) - missing_series.values),
                })
                st.dataframe(miss_df, use_container_width=True, hide_index=True)

            with col_r:
                fig = px.bar(
                    x=missing_series.index,
                    y=missing_series.values,
                    color=missing_series.values,
                    color_continuous_scale="Reds",
                    text=missing_series.values,
                    labels={"x": "Column", "y": "Missing Count"},
                    title="Missing Count by Column",
                )
                fig.update_traces(textposition="outside")
                fig.update_layout(
                    height=360, showlegend=False, coloraxis_showscale=False,
                    margin=dict(t=44, b=40, l=10, r=10),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, use_container_width=True)

    # ── Duplicate records ─────────────────────────────────────────────────────
    with tab_dupes:
        dup_count = df.duplicated().sum()
        unique    = len(df) - dup_count

        fig = go.Figure(go.Pie(
            labels=["Unique Records", "Duplicates"],
            values=[unique, max(dup_count, 0)],
            hole=0.5,
            marker_colors=["#2E86AB", "#DC3545"],
            textinfo="label+percent",
        ))
        fig.update_layout(
            height=320, margin=dict(t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        c_left, c_right = st.columns([1, 1])
        with c_left:
            st.plotly_chart(fig, use_container_width=True)
        with c_right:
            st.metric("Total Records",   f"{len(df):,}")
            st.metric("Unique Records",  f"{unique:,}")
            st.metric("Duplicate Rows",  f"{dup_count:,}",
                      delta=f"{dup_count/len(df)*100:.1f}% of total",
                      delta_color="inverse")
            if dup_count > 0:
                st.warning(
                    f"{dup_count} duplicate rows found. "
                    "Consider removing them before analysis."
                )
            else:
                st.success("No duplicate rows detected.")

    # ── Column schema ─────────────────────────────────────────────────────────
    with tab_schema:
        dtype_rows = []
        for col in df.columns:
            dtype_rows.append({
                "Column": col,
                "Data Type": str(df[col].dtype),
                "Category": (
                    "Numeric" if pd.api.types.is_numeric_dtype(df[col])
                    else "DateTime" if pd.api.types.is_datetime64_any_dtype(df[col])
                    else "Categorical"
                ),
                "Non-Null": int(df[col].notna().sum()),
                "Null Count": int(df[col].isnull().sum()),
                "Null %": f"{df[col].isnull().mean()*100:.1f}%",
                "Unique Values": int(df[col].nunique()),
                "Sample": str(df[col].dropna().iloc[0]) if df[col].notna().any() else "—",
            })
        schema_df = pd.DataFrame(dtype_rows)
        st.dataframe(schema_df, use_container_width=True, hide_index=True)

        # dtype distribution donut
        dtype_counts = schema_df["Category"].value_counts().reset_index()
        dtype_counts.columns = ["Type", "Count"]
        fig2 = px.pie(dtype_counts, names="Type", values="Count",
                      hole=0.45, title="Column Type Distribution",
                      color_discrete_sequence=["#2E86AB", "#28A745", "#FD7E14"])
        fig2.update_traces(textinfo="label+percent")
        fig2.update_layout(height=280, margin=dict(t=44,b=10),
                            paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

    # ── Descriptive stats ─────────────────────────────────────────────────────
    with tab_stats:
        desc = get_descriptive_stats(df)
        if desc.empty:
            st.info("No numeric columns for statistics.")
        else:
            st.dataframe(desc, use_container_width=True)

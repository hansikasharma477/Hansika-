"""
Data Quality Report — missing values, duplicates, column schema,
outlier detection, statistical summary, and professional recommendations.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.data_processor import get_data_quality_report, get_descriptive_stats
from utils.analytics import get_outlier_summary
from utils.styles import insight_box


def _quality_badge(score: int) -> str:
    if score >= 90:
        cls, label, desc = "excellent", "Excellent", "Data is clean and analysis-ready."
    elif score >= 75:
        cls, label, desc = "good", "Good", "Minor issues — suitable for most analyses."
    elif score >= 50:
        cls, label, desc = "fair", "Fair", "Moderate issues — review before drawing conclusions."
    else:
        cls, label, desc = "poor", "Needs Work", "Significant data quality issues detected."
    return (
        f'<div style="display:flex;align-items:center;gap:22px;margin-bottom:20px">'
        f'  <div class="quality-score {cls}">{score}</div>'
        f'  <div>'
        f'    <div style="font-size:1.3rem;font-weight:700;color:#1E3A5F">{label} Quality</div>'
        f'    <div style="color:#5A6474;font-size:0.88rem">Score out of 100 · {desc}</div>'
        f'  </div>'
        f'</div>'
    )


def render_quality_report(df: pd.DataFrame) -> None:
    """Render the complete data quality report with tabs."""

    quality = get_data_quality_report(df)

    # ── Quality score badge ───────────────────────────────────────────────────
    st.markdown(_quality_badge(quality["quality_score"]), unsafe_allow_html=True)

    # ── Summary metrics row ───────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Rows",      f"{quality['total_rows']:,}")
    c2.metric("Total Columns",   quality["total_columns"])
    c3.metric("Missing Values",  f"{quality['missing_cells']:,}",
              delta=f"{quality['missing_pct']}%", delta_color="inverse")
    c4.metric("Duplicate Rows",  f"{quality['duplicate_rows']:,}",
              delta=f"{quality['duplicate_pct']}%", delta_color="inverse")
    c5.metric("Memory",          f"{quality['memory_usage_mb']} MB")

    # ── Recommendations ───────────────────────────────────────────────────────
    _render_recommendations(df, quality)

    st.divider()

    # ── Tabbed detail sections ────────────────────────────────────────────────
    tabs = st.tabs([
        "🔍 Missing Values",
        "♻️ Duplicates",
        "📋 Column Schema",
        "🎯 Outlier Detection",
        "📊 Statistical Summary",
    ])

    # Tab 1: Missing values
    with tabs[0]:
        _tab_missing(df)

    # Tab 2: Duplicates
    with tabs[1]:
        _tab_duplicates(df)

    # Tab 3: Schema
    with tabs[2]:
        _tab_schema(df)

    # Tab 4: Outliers
    with tabs[3]:
        _tab_outliers(df)

    # Tab 5: Statistics
    with tabs[4]:
        _tab_stats(df)


# ── Tab renderers ─────────────────────────────────────────────────────────────

def _tab_missing(df: pd.DataFrame) -> None:
    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values(ascending=False)

    if missing.empty:
        st.success("✅ No missing values detected across all columns.")
        insight_box(
            "Recommendation",
            "Clean data with no missing values allows reliable aggregation, "
            "correlation analysis, and machine learning model training without "
            "requiring imputation steps."
        )
        return

    col_l, col_r = st.columns([1, 1])
    with col_l:
        st.subheader(f"{len(missing)} columns with missing values")
        miss_df = pd.DataFrame({
            "Column":       missing.index,
            "Missing":      missing.values,
            "Missing %":    (missing.values / len(df) * 100).round(2),
            "Non-Null":     len(df) - missing.values,
            "Severity":     ["High" if v > 10 else "Medium" if v > 5 else "Low"
                             for v in (missing.values / len(df) * 100)],
        })
        st.dataframe(miss_df, use_container_width=True, hide_index=True)

    with col_r:
        fig = px.bar(
            x=missing.index, y=missing.values,
            color=missing.values,
            color_continuous_scale="Reds",
            text=missing.values,
            labels={"x": "Column", "y": "Missing Count"},
            title="Missing Values by Column",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            height=340, coloraxis_showscale=False,
            margin=dict(t=44, b=44, l=8, r=8),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    high_miss = [c for c in missing.index if missing[c] / len(df) > 0.10]
    if high_miss:
        insight_box(
            "Recommendation",
            f"Columns <strong>{', '.join(high_miss)}</strong> have >10% missing values. "
            "Consider: (1) mean/median imputation for numeric columns, "
            "(2) mode imputation for categorical columns, or "
            "(3) excluding these columns if missing rate exceeds 30%."
        )


def _tab_duplicates(df: pd.DataFrame) -> None:
    dup_count = df.duplicated().sum()
    unique    = len(df) - dup_count

    col_l, col_r = st.columns([1, 1])
    with col_l:
        fig = go.Figure(go.Pie(
            labels=["Unique Records", "Duplicates"],
            values=[unique, max(dup_count, 0)],
            hole=0.50,
            marker_colors=["#2E86AB", "#DC3545"],
            textinfo="label+percent",
        ))
        fig.update_layout(height=290, margin=dict(t=20, b=20),
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        st.metric("Total Records",  f"{len(df):,}")
        st.metric("Unique Records", f"{unique:,}")
        st.metric("Duplicate Rows", f"{dup_count:,}",
                  delta=f"{dup_count/len(df)*100:.1f}% of total",
                  delta_color="inverse")

    if dup_count > 0:
        st.warning(f"⚠️ {dup_count:,} duplicate rows found.")
        insight_box(
            "Recommendation",
            f"Removing {dup_count:,} duplicates will improve the accuracy of all "
            "sum and count aggregations. Use <code>df.drop_duplicates()</code> "
            "before performing aggregated reporting."
        )
        # Show sample duplicates
        with st.expander("View sample duplicate rows"):
            dup_rows = df[df.duplicated(keep=False)].head(20)
            st.dataframe(dup_rows, use_container_width=True, hide_index=True)
    else:
        st.success("✅ No duplicate rows detected — data is fully unique.")
        insight_box(
            "Recommendation",
            "All records are unique. Aggregation operations such as SUM, COUNT, "
            "and GROUP BY will produce accurate results."
        )


def _tab_schema(df: pd.DataFrame) -> None:
    rows = []
    for col in df.columns:
        is_num = pd.api.types.is_numeric_dtype(df[col])
        is_dt  = pd.api.types.is_datetime64_any_dtype(df[col])
        rows.append({
            "Column":       col,
            "Data Type":    str(df[col].dtype),
            "Category":     "Numeric" if is_num else "DateTime" if is_dt else "Categorical",
            "Non-Null":     int(df[col].notna().sum()),
            "Null Count":   int(df[col].isnull().sum()),
            "Null %":       f"{df[col].isnull().mean()*100:.1f}%",
            "Unique Values":int(df[col].nunique()),
            "Sample":       str(df[col].dropna().iloc[0]) if df[col].notna().any() else "—",
        })
    schema_df = pd.DataFrame(rows)
    st.dataframe(schema_df, use_container_width=True, hide_index=True)

    # Distribution donut
    dtype_counts = schema_df["Category"].value_counts().reset_index()
    dtype_counts.columns = ["Type", "Count"]
    fig = px.pie(dtype_counts, names="Type", values="Count",
                 hole=0.45, title="Column Type Distribution",
                 color_discrete_sequence=["#2E86AB", "#28A745", "#FD7E14"])
    fig.update_traces(textinfo="label+percent")
    fig.update_layout(height=280, margin=dict(t=44, b=10),
                      paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

    num_cols = [r["Column"] for r in rows if r["Category"] == "Numeric"]
    cat_cols = [r["Column"] for r in rows if r["Category"] == "Categorical"]
    insight_box(
        "Schema Summary",
        f"Dataset contains <strong>{len(num_cols)} numeric</strong> and "
        f"<strong>{len(cat_cols)} categorical</strong> columns. "
        f"Ensure numeric columns are not stored as text (object dtype) before analysis — "
        f"cast with <code>pd.to_numeric()</code> where needed."
    )


def _tab_outliers(df: pd.DataFrame) -> None:
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not num_cols:
        st.info("No numeric columns for outlier analysis.")
        return

    outlier_df = get_outlier_summary(df)
    st.subheader("IQR-Based Outlier Detection")
    st.dataframe(outlier_df, use_container_width=True, hide_index=True)

    # Visualise outlier counts
    if not outlier_df.empty and outlier_df["Outlier Count"].sum() > 0:
        fig = px.bar(
            outlier_df[outlier_df["Outlier Count"] > 0],
            x="Column", y="Outlier Count",
            color="Outlier Count",
            color_continuous_scale="Oranges",
            text="Outlier Count",
            title="Outlier Count by Column",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            height=320, coloraxis_showscale=False,
            margin=dict(t=44, b=44, l=8, r=8),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    # Box plots
    st.subheader("Distribution Box Plots")
    selected_col = st.selectbox("Select column for box plot", num_cols, key="outlier_box_col")
    if selected_col:
        fig2 = px.box(df, y=selected_col, points="outliers",
                      title=f"{selected_col} — Box Plot with Outliers",
                      color_discrete_sequence=["#2E86AB"])
        fig2.update_layout(height=380, margin=dict(t=44, b=20),
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

    total_outliers = outlier_df["Outlier Count"].sum()
    if total_outliers > 0:
        insight_box(
            "Recommendation",
            f"<strong>{total_outliers}</strong> outliers detected across numeric columns. "
            "Investigate whether these are: (1) data entry errors — correct or remove, "
            "(2) legitimate business anomalies — retain and flag, or "
            "(3) system artefacts — exclude from analysis. "
            "Never remove outliers without business justification."
        )
    else:
        insight_box(
            "Recommendation",
            "No statistical outliers detected. All numeric values fall within "
            "1.5× the interquartile range — distributions appear clean."
        )


def _tab_stats(df: pd.DataFrame) -> None:
    desc = get_descriptive_stats(df)
    if desc.empty:
        st.info("No numeric columns available for statistical analysis.")
        return

    st.subheader("Descriptive Statistics")
    st.dataframe(desc, use_container_width=True)

    # Skewness chart
    if "skewness" in desc.columns:
        skew_data = desc["skewness"].dropna().reset_index()
        skew_data.columns = ["Column", "Skewness"]
        skew_data["Type"] = skew_data["Skewness"].apply(
            lambda v: "Right-skewed" if v > 0.5 else "Left-skewed" if v < -0.5 else "Symmetric"
        )
        fig = px.bar(
            skew_data, x="Column", y="Skewness",
            color="Type",
            color_discrete_map={
                "Right-skewed": "#FD7E14",
                "Left-skewed":  "#2E86AB",
                "Symmetric":    "#28A745",
            },
            title="Skewness by Column (|value| > 0.5 = notable skew)",
            text=skew_data["Skewness"].round(3),
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            height=340, xaxis_tickangle=-20,
            margin=dict(t=48, b=48, l=8, r=8),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    insight_box(
        "Statistical Interpretation",
        "Columns with high skewness (|skew| > 1) may benefit from log or square-root "
        "transformation before statistical modelling. High kurtosis (>3) indicates "
        "heavy tails — check for outliers. A skewness near 0 indicates a symmetric, "
        "approximately normal distribution."
    )


# ── Recommendations panel ─────────────────────────────────────────────────────

def _render_recommendations(df: pd.DataFrame, quality: dict) -> None:
    """Render a prioritised list of data quality recommendations."""
    recs = []

    score = quality["quality_score"]
    if quality["missing_cells"] > 0:
        recs.append(
            f"🔴 <strong>Missing Values:</strong> {quality['missing_cells']:,} cells "
            f"({quality['missing_pct']}%) are missing. Apply imputation or investigate "
            "data collection processes."
        )
    if quality["duplicate_rows"] > 0:
        recs.append(
            f"🟠 <strong>Duplicate Records:</strong> {quality['duplicate_rows']:,} rows "
            f"({quality['duplicate_pct']}%) are exact duplicates. "
            "Remove before aggregation."
        )
    if score >= 90:
        recs.append(
            "🟢 <strong>Overall Quality:</strong> Dataset scores "
            f"{score}/100 — excellent quality, ready for analysis and reporting."
        )
    elif score >= 75:
        recs.append(
            f"🟡 <strong>Overall Quality:</strong> Dataset scores {score}/100. "
            "Address the issues above for higher reliability."
        )
    else:
        recs.append(
            f"🔴 <strong>Overall Quality:</strong> Dataset scores {score}/100. "
            "Significant cleaning is recommended before using this data for decisions."
        )

    if recs:
        insight_box(
            "Data Quality Recommendations",
            "<br>".join(f'<div style="margin-bottom:5px">{r}</div>' for r in recs),
        )

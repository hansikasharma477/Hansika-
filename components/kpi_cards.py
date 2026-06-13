"""
KPI cards and summary metrics dashboard.
Renders colour-coded metric cards and top-performer analysis.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from utils.analytics import top_n_by_column, _guess_col


def render_kpi_section(df: pd.DataFrame) -> None:
    """Render KPI cards tailored to the dataset's schema."""

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols     = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not numeric_cols:
        st.info("No numeric columns found for KPI analysis.")
        return

    # ── Smart column detection ───────────────────────────────────────────────
    sales_col   = _guess_col(numeric_cols, ["sales", "revenue", "amount"]) or numeric_cols[0]
    profit_col  = _guess_col(numeric_cols, ["profit", "margin", "earnings"])
    units_col   = _guess_col(numeric_cols, ["units", "quantity", "qty", "orders", "count"])
    rating_col  = _guess_col(numeric_cols, ["rating", "score", "satisfaction"])
    prod_col    = _guess_col(cat_cols, ["product", "item", "name", "sku"])
    cat_col     = _guess_col(cat_cols, ["category", "segment", "type", "department"])

    # ── Build KPI values ─────────────────────────────────────────────────────
    total_sales   = df[sales_col].sum()
    avg_sales     = df[sales_col].mean()
    total_orders  = int(df[units_col].sum()) if units_col else len(df)
    best_product  = (df.groupby(prod_col)[sales_col].sum().idxmax()
                     if prod_col else "N/A")
    top_category  = (df.groupby(cat_col)[sales_col].sum().idxmax()
                     if cat_col else "N/A")
    total_profit  = df[profit_col].sum() if profit_col else None
    avg_rating    = df[rating_col].mean() if rating_col else None

    # ── KPI card HTML ─────────────────────────────────────────────────────────
    def _card(icon, label, value, delta="", color_class=""):
        delta_html = f'<div class="kpi-delta">▲ {delta}</div>' if delta else ""
        return (
            f'<div class="kpi-card {color_class}">'
            f'  <div class="kpi-icon">{icon}</div>'
            f'  <div class="kpi-label">{label}</div>'
            f'  <div class="kpi-value">{value}</div>'
            f'  {delta_html}'
            f'</div>'
        )

    cards_html = '<div class="kpi-grid">'
    cards_html += _card("💰", "Total Sales",
                        f"${total_sales:,.0f}", color_class="")
    cards_html += _card("📦", "Total Units Sold" if units_col else "Total Records",
                        f"{total_orders:,}", color_class="green")
    cards_html += _card("📊", "Avg Sale Value",
                        f"${avg_sales:,.2f}", color_class="teal")
    cards_html += _card("🏆", "Best-Selling Product",
                        str(best_product)[:22], color_class="orange")
    cards_html += _card("🥇", "Top Category",
                        str(top_category)[:22], color_class="purple")
    if total_profit is not None:
        margin = total_profit / total_sales * 100 if total_sales else 0
        cards_html += _card("📈", "Total Profit",
                            f"${total_profit:,.0f}",
                            delta=f"{margin:.1f}% margin",
                            color_class="green")
    if avg_rating is not None:
        cards_html += _card("⭐", "Avg Customer Rating",
                            f"{avg_rating:.2f} / 5", color_class="teal")
    cards_html += "</div>"

    st.markdown(cards_html, unsafe_allow_html=True)

    st.divider()

    # ── Top performing categories ────────────────────────────────────────────
    if cat_col and sales_col:
        st.subheader("Top Category Performance")
        c1, c2 = st.columns(2)
        with c1:
            agg_func = st.radio("Metric", ["sum", "mean", "count"], horizontal=True, key="kpi_agg")
        with c2:
            top_n = st.slider("Top N", 3, 15, 8, key="kpi_topn")

        top_df    = top_n_by_column(df, cat_col, sales_col, n=top_n, agg=agg_func)
        agg_colname = f"{agg_func}_{sales_col}"

        fig = px.bar(
            top_df,
            x=agg_colname,
            y=cat_col,
            orientation="h",
            color=agg_colname,
            color_continuous_scale=["#2E86AB", "#1E3A5F"],
            text=top_df[agg_colname].apply(lambda v: f"${v:,.0f}" if agg_func in ("sum","mean") else f"{v:,}"),
            title=f"Top {top_n} {cat_col} — {agg_func.capitalize()} of {sales_col}",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            height=max(320, top_n * 38),
            yaxis=dict(autorange="reversed"),
            coloraxis_showscale=False,
            margin=dict(t=48, b=16, l=10, r=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # ── Min / Max / Std summary table ────────────────────────────────────────
    st.subheader("Column Statistics Summary")
    rows = []
    for col in numeric_cols:
        s = df[col].dropna()
        rows.append({
            "Column": col,
            "Total": f"{s.sum():,.2f}",
            "Mean":  f"{s.mean():,.3f}",
            "Median":f"{s.median():,.3f}",
            "Min":   f"{s.min():,.3f}",
            "Max":   f"{s.max():,.3f}",
            "Std":   f"{s.std():,.3f}",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # ── Product-level breakdown (if product col exists) ──────────────────────
    if prod_col and sales_col:
        st.divider()
        st.subheader("Product-Level Breakdown")
        top_n_prod = st.slider("Top N products", 5, 20, 10, key="kpi_prodtop")
        top_prod = top_n_by_column(df, prod_col, sales_col, n=top_n_prod, agg="sum")
        agg_name = f"sum_{sales_col}"
        fig2 = px.bar(
            top_prod, x=prod_col, y=agg_name,
            color=agg_name,
            color_continuous_scale="Blues",
            text=top_prod[agg_name].apply(lambda v: f"${v:,.0f}"),
            title=f"Top {top_n_prod} Products by {sales_col}",
        )
        fig2.update_traces(textposition="outside")
        fig2.update_layout(
            height=400,
            xaxis_tickangle=-30,
            coloraxis_showscale=False,
            margin=dict(t=48, b=60),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig2, use_container_width=True)

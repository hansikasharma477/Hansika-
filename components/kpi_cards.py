"""
KPI Dashboard — colour-coded metric cards with growth indicators,
trend arrows, top-performer charts, and a business insights panel.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from utils.analytics import top_n_by_column, compute_period_growth, _guess
from utils.styles import insight_box


def render_kpi_section(df: pd.DataFrame) -> None:
    """Render the full KPI dashboard."""

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not num_cols:
        st.info("No numeric columns found for KPI analysis.")
        return

    # ── Smart column detection ────────────────────────────────────────────────
    sales_col   = _guess(num_cols, ["sales", "revenue", "amount"]) or num_cols[0]
    profit_col  = _guess(num_cols, ["profit", "margin", "earnings"])
    units_col   = _guess(num_cols, ["units", "quantity", "qty"])
    rating_col  = _guess(num_cols, ["rating", "score", "satisfaction"])
    prod_col    = _guess(cat_cols, ["product", "item", "name", "sku"])
    cat_col     = _guess(cat_cols, ["category", "segment", "type", "department"])
    date_col_   = _infer_date(df)

    # ── Computed values ───────────────────────────────────────────────────────
    total_sales   = df[sales_col].sum()
    avg_sales     = df[sales_col].mean()
    total_orders  = int(df[units_col].sum()) if units_col else len(df)
    total_profit  = df[profit_col].sum() if profit_col else None
    margin_pct    = (total_profit / total_sales * 100) if (total_profit is not None and total_sales) else None
    best_product  = df.groupby(prod_col)[sales_col].sum().idxmax() if prod_col else "—"
    top_category  = df.groupby(cat_col)[sales_col].sum().idxmax()  if cat_col  else "—"
    avg_rating    = df[rating_col].mean() if rating_col else None

    # Growth vs prior period
    if date_col_:
        growth_pct, direction = compute_period_growth(df, date_col_, sales_col)
        arrow = "▲" if direction == "up" else "▼" if direction == "down" else "▶"
        growth_class = "up" if direction == "up" else "down" if direction == "down" else "flat"
        delta_html = (
            f'<div class="kpi-delta {growth_class}">'
            f'  {arrow} {abs(growth_pct):.1f}% vs prior period'
            f'</div>'
        )
    else:
        delta_html = ""

    # ── KPI card HTML ─────────────────────────────────────────────────────────
    def _card(icon, label, value, delta_extra="", color="blue"):
        return (
            f'<div class="kpi-card {color}">'
            f'  <div class="kpi-icon">{icon}</div>'
            f'  <div class="kpi-label">{label}</div>'
            f'  <div class="kpi-value">{value}</div>'
            f'  {delta_extra}'
            f'</div>'
        )

    cards = ""
    cards += _card("💰", "Total Sales",       f"${total_sales:,.0f}", delta_html, "blue")
    cards += _card("📦", "Total Units Sold" if units_col else "Total Orders",
                   f"{total_orders:,}", "", "green")
    cards += _card("📊", "Avg Sale Value",    f"${avg_sales:,.2f}",   "", "teal")
    cards += _card("🏆", "Best-Selling Product",
                   str(best_product)[:20], "", "orange")
    cards += _card("🥇", "Top Category",
                   str(top_category)[:20], "", "purple")
    if total_profit is not None:
        cards += _card("📈", "Total Profit",
                       f"${total_profit:,.0f}",
                       f'<div class="kpi-delta up">↑ {margin_pct:.1f}% margin</div>' if margin_pct else "",
                       "green")
    if avg_rating is not None:
        stars = "★" * round(avg_rating) + "☆" * (5 - round(avg_rating))
        cards += _card("⭐", "Avg Customer Rating",
                       f"{avg_rating:.2f} / 5",
                       f'<div class="kpi-delta flat">{stars}</div>',
                       "gold")

    st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)

    # ── Business insights panel ───────────────────────────────────────────────
    _render_insights(df, sales_col, profit_col, prod_col, cat_col, date_col_,
                     total_sales, total_profit, margin_pct, direction if date_col_ else "flat",
                     growth_pct if date_col_ else 0.0)

    st.divider()

    # ── Top category performance chart ────────────────────────────────────────
    if cat_col and sales_col:
        st.subheader("Category Performance")
        c1, c2 = st.columns([1, 3])
        with c1:
            agg_func = st.radio("Metric", ["sum", "mean", "count"],
                                horizontal=False, key="kpi_agg")
            top_n    = st.slider("Top N", 3, 12, 6, key="kpi_topn")
        with c2:
            top_df   = top_n_by_column(df, cat_col, sales_col, n=top_n, agg=agg_func)
            agg_name = f"{agg_func}_{sales_col}"
            fig = px.bar(
                top_df, x=agg_name, y=cat_col, orientation="h",
                color=agg_name,
                color_continuous_scale=["#2E86AB", "#1E3A5F"],
                text=top_df[agg_name].apply(
                    lambda v: f"${v:,.0f}" if agg_func in ("sum", "mean") else f"{v:,}"
                ),
                title=f"Top {top_n} {cat_col} — {agg_func.capitalize()} of {sales_col}",
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(
                height=max(280, top_n * 42),
                yaxis=dict(autorange="reversed"),
                coloraxis_showscale=False,
                margin=dict(t=48, b=12, l=8, r=24),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # ── Product breakdown ─────────────────────────────────────────────────────
    if prod_col and sales_col:
        st.subheader("Product Performance Breakdown")
        top_n_p = st.slider("Top N products", 5, 20, 10, key="kpi_prod")
        top_p   = top_n_by_column(df, prod_col, sales_col, n=top_n_p, agg="sum")
        a_name  = f"sum_{sales_col}"
        fig2 = px.bar(
            top_p, x=prod_col, y=a_name,
            color=a_name,
            color_continuous_scale="Blues",
            text=top_p[a_name].apply(lambda v: f"${v:,.0f}"),
            title=f"Top {top_n_p} Products by {sales_col}",
        )
        fig2.update_traces(textposition="outside")
        fig2.update_layout(
            height=420, xaxis_tickangle=-30, coloraxis_showscale=False,
            margin=dict(t=48, b=64, l=8, r=8),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # ── Statistics summary table ──────────────────────────────────────────────
    st.subheader("Column Statistics")
    rows = []
    for col in num_cols:
        s = df[col].dropna()
        rows.append({
            "Column":  col,
            "Total":   f"{s.sum():,.2f}",
            "Mean":    f"{s.mean():,.3f}",
            "Median":  f"{s.median():,.3f}",
            "Min":     f"{s.min():,.3f}",
            "Max":     f"{s.max():,.3f}",
            "Std Dev": f"{s.std():,.3f}",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


# ── Private helpers ───────────────────────────────────────────────────────────

def _render_insights(df, sales_col, profit_col, prod_col, cat_col, date_col,
                     total_sales, total_profit, margin_pct, direction, growth_pct):
    """Render the business insights panel below the KPI cards."""
    insights = []

    # Trend insight
    if date_col and direction != "flat":
        word = "growth" if direction == "up" else "decline"
        emoji = "📈" if direction == "up" else "📉"
        insights.append(
            f"{emoji} <strong>Revenue {word.capitalize()}:</strong> "
            f"{sales_col.capitalize()} has {'increased' if direction=='up' else 'decreased'} "
            f"by {abs(growth_pct):.1f}% compared to the prior period."
        )

    # Margin insight
    if margin_pct is not None:
        quality = "strong" if margin_pct > 25 else "healthy" if margin_pct > 15 else "thin"
        insights.append(
            f"💰 <strong>Profit Margin:</strong> {margin_pct:.1f}% — a {quality} margin. "
            + ("Consider cost optimisation strategies." if quality == "thin" else
               "Maintain current pricing and cost controls.")
        )

    # Top product concentration
    if prod_col and sales_col:
        top1_val = df.groupby(prod_col)[sales_col].sum().max()
        share    = top1_val / total_sales * 100 if total_sales else 0
        if share > 30:
            insights.append(
                f"⚠️ <strong>Concentration Risk:</strong> The top product accounts for "
                f"{share:.1f}% of total {sales_col}. Diversifying the portfolio "
                f"reduces dependency on a single product."
            )

    if insights:
        insight_box(
            "Business Insights",
            "<br>".join(f'<div style="margin-bottom:6px">{i}</div>' for i in insights),
        )


def _infer_date(df: pd.DataFrame):
    from utils.analytics import infer_date_column
    return infer_date_column(df)

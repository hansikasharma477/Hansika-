"""
Visualization dashboard — 8 interactive chart types powered by Plotly.
All charts are driven entirely by the loaded dataset; no hardcoded values.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.analytics import infer_date_column, _guess


# ── Shared layout helper ──────────────────────────────────────────────────────

def _apply_layout(fig, height: int = 430, title: str = "") -> go.Figure:
    fig.update_layout(
        height=height,
        title_text=title or fig.layout.title.text,
        title_font_size=14,
        margin=dict(t=52, b=38, l=10, r=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Helvetica, Arial, sans-serif", size=12),
        legend=dict(bgcolor="rgba(255,255,255,0.6)", borderwidth=0),
    )
    return fig


def render_charts(df: pd.DataFrame) -> None:
    """Render the full chart dashboard in labelled tabs."""

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not num_cols:
        st.warning("No numeric columns available for visualization.")
        return

    # Smart defaults
    sales_col  = _guess(num_cols, ["sales", "revenue", "amount"]) or num_cols[0]
    profit_col = _guess(num_cols, ["profit", "margin"])
    prod_col   = _guess(cat_cols, ["product", "item", "name"])
    cat_col    = _guess(cat_cols, ["category", "segment", "type"])
    region_col = _guess(cat_cols, ["region", "area", "zone", "state"])
    date_col   = infer_date_column(df)

    tabs = st.tabs([
        "📈 Sales Trend",
        "📊 Product Sales",
        "🥧 Category Pie",
        "📅 Monthly Revenue",
        "🔥 Correlation",
        "📉 Histogram",
        "⚡ Scatter Plot",
        "🗺 Regional Analysis",
    ])

    # ── 1. Sales Trend ────────────────────────────────────────────────────────
    with tabs[0]:
        st.subheader("Sales Trend Over Time")
        if date_col is None:
            st.info("No date column detected. The dataset needs a Date/Time column for trend analysis.")
        else:
            temp = df.copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            temp = temp.dropna(subset=[date_col]).sort_values(date_col)

            c1, c2 = st.columns(2)
            with c1:
                trend_metrics = st.multiselect(
                    "Metrics to plot", num_cols,
                    default=[sales_col] + ([profit_col] if profit_col else []),
                    key="trend_metrics",
                )
            with c2:
                freq = st.selectbox("Aggregation period",
                                    ["Monthly", "Weekly", "Daily"], key="trend_freq")

            rule_map = {"Monthly": "ME", "Weekly": "W", "Daily": "D"}

            if trend_metrics:
                grp = temp.resample(rule_map[freq], on=date_col)[trend_metrics].sum().reset_index()
                fig = px.line(
                    grp, x=date_col, y=trend_metrics,
                    title=f"{freq} {', '.join(trend_metrics)} Trend",
                    markers=True,
                    color_discrete_sequence=px.colors.qualitative.Bold,
                )
                fig.update_traces(line_width=2.2)
                st.plotly_chart(_apply_layout(fig), use_container_width=True)
            else:
                st.info("Select at least one metric above.")

    # ── 2. Product Wise Sales ─────────────────────────────────────────────────
    with tabs[1]:
        st.subheader("Product Performance")
        c1, c2, c3 = st.columns(3)
        with c1:
            prod_col_sel = st.selectbox(
                "Group by", cat_cols,
                index=cat_cols.index(prod_col) if prod_col in cat_cols else 0,
                key="prod_grp",
            )
        with c2:
            val_col = st.selectbox(
                "Value", num_cols,
                index=num_cols.index(sales_col) if sales_col in num_cols else 0,
                key="prod_val",
            )
        with c3:
            agg = st.selectbox("Aggregation", ["sum", "mean", "count"], key="prod_agg")

        top_n = st.slider("Top N", 5, 25, 12, key="prod_topn")
        grouped = df.groupby(prod_col_sel)[val_col].agg(agg).nlargest(top_n).reset_index()
        grouped.columns = [prod_col_sel, "value"]
        text_fmt = grouped["value"].apply(
            lambda v: f"${v:,.0f}" if agg in ("sum", "mean") else f"{v:,}"
        )
        fig = px.bar(
            grouped, x=prod_col_sel, y="value",
            color="value",
            color_continuous_scale=["#2E86AB", "#1E3A5F"],
            text=text_fmt,
            title=f"Top {top_n} {prod_col_sel} — {agg.capitalize()} of {val_col}",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            height=450, xaxis_tickangle=-30, coloraxis_showscale=False,
            margin=dict(t=52, b=72, l=8, r=8),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── 3. Category Pie ───────────────────────────────────────────────────────
    with tabs[2]:
        st.subheader("Category Distribution")
        if not cat_cols:
            st.info("No categorical columns found.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                pie_cat = st.selectbox(
                    "Category", cat_cols,
                    index=cat_cols.index(cat_col) if cat_col in cat_cols else 0,
                    key="pie_cat",
                )
            with c2:
                pie_val = st.selectbox("Value", ["Count"] + num_cols, key="pie_val")
            max_slices = st.slider("Max slices", 3, 15, 8, key="pie_n")

            if pie_val == "Count":
                pie_df = df[pie_cat].value_counts().head(max_slices).reset_index()
                pie_df.columns = [pie_cat, "Count"]
                vcol = "Count"
            else:
                pie_df = df.groupby(pie_cat)[pie_val].sum().nlargest(max_slices).reset_index()
                vcol   = pie_val

            fig = px.pie(
                pie_df, names=pie_cat, values=vcol,
                title=f"{pie_cat} — {pie_val} Share",
                hole=0.38,
                color_discrete_sequence=px.colors.qualitative.Bold,
            )
            fig.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(_apply_layout(fig, 450), use_container_width=True)

    # ── 4. Monthly Revenue ────────────────────────────────────────────────────
    with tabs[3]:
        st.subheader("Monthly Revenue")
        if date_col is None:
            st.info("No date column detected.")
        else:
            temp = df.copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            temp = temp.dropna(subset=[date_col])

            c1, c2 = st.columns(2)
            with c1:
                rev_col = st.selectbox(
                    "Revenue metric", num_cols,
                    index=num_cols.index(sales_col) if sales_col in num_cols else 0,
                    key="monthly_metric",
                )
            with c2:
                color_by = st.selectbox("Breakdown by", ["None"] + cat_cols, key="monthly_color")

            if color_by == "None":
                monthly = temp.resample("ME", on=date_col)[rev_col].sum().reset_index()
                monthly.columns = [date_col, rev_col]
                monthly["Month"] = monthly[date_col].dt.strftime("%b %Y")
                median_val = monthly[rev_col].median()

                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=monthly["Month"],
                    y=monthly[rev_col],
                    marker_color=[
                        "#1E3A5F" if v >= median_val else "#2E86AB"
                        for v in monthly[rev_col]
                    ],
                    text=[f"${v:,.0f}" for v in monthly[rev_col]],
                    textposition="outside",
                    name=rev_col,
                ))
                fig.add_trace(go.Scatter(
                    x=monthly["Month"], y=monthly[rev_col],
                    mode="lines+markers",
                    line=dict(color="#FD7E14", width=2, dash="dot"),
                    marker=dict(size=6),
                    name="Trend",
                ))
                fig.update_layout(
                    title=f"Monthly {rev_col}",
                    height=450, xaxis_tickangle=-30,
                    margin=dict(t=52, b=64, l=8, r=8),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                )
            else:
                temp["_month"] = temp[date_col].dt.to_period("M").astype(str)
                monthly = temp.groupby(["_month", color_by])[rev_col].sum().reset_index()
                monthly.columns = ["Month", color_by, rev_col]
                fig = px.bar(
                    monthly, x="Month", y=rev_col, color=color_by,
                    barmode="stack",
                    title=f"Monthly {rev_col} by {color_by}",
                    color_discrete_sequence=px.colors.qualitative.Bold,
                )
                fig.update_layout(
                    height=450, xaxis_tickangle=-30,
                    margin=dict(t=52, b=64, l=8, r=8),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                )

            st.plotly_chart(fig, use_container_width=True)

    # ── 5. Correlation Matrix ─────────────────────────────────────────────────
    with tabs[4]:
        st.subheader("Correlation Matrix")
        if len(num_cols) < 2:
            st.info("At least 2 numeric columns are required.")
        else:
            sel = st.multiselect(
                "Select columns",
                num_cols,
                default=num_cols[:min(8, len(num_cols))],
                key="corr_sel",
            )
            if len(sel) >= 2:
                corr = df[sel].corr().round(3)
                fig = px.imshow(
                    corr,
                    color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1,
                    text_auto=True,
                    title="Pearson Correlation Matrix",
                    aspect="auto",
                )
                fig.update_layout(
                    height=max(380, len(sel) * 56),
                    margin=dict(t=52, b=20, l=10, r=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, use_container_width=True)

                # Strongest pair callouts
                mask   = ~np.eye(len(corr), dtype=bool)
                pairs  = corr.where(mask).abs().unstack().dropna().sort_values(ascending=False)
                if not pairs.empty:
                    top3 = pairs.head(3)
                    msgs = []
                    for (a, b), v in top3.items():
                        direction = "positive" if corr.loc[a, b] > 0 else "negative"
                        msgs.append(f"**{a}** ↔ **{b}**: {direction} ({v:.3f})")
                    st.info("Strongest correlations:\n\n" + "\n\n".join(msgs))
            else:
                st.info("Select at least 2 columns.")

    # ── 6. Histogram ──────────────────────────────────────────────────────────
    with tabs[5]:
        st.subheader("Distribution Analysis")
        c1, c2, c3 = st.columns(3)
        with c1:
            hist_col = st.selectbox("Column", num_cols, key="hist_col")
        with c2:
            bins = st.slider("Bins", 5, 100, 30, key="hist_bins")
        with c3:
            h_color = st.selectbox("Color by", ["None"] + cat_cols, key="hist_color")
        fig = px.histogram(
            df, x=hist_col, nbins=bins,
            color=None if h_color == "None" else h_color,
            marginal="box",
            title=f"Distribution of {hist_col}",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(_apply_layout(fig), use_container_width=True)

    # ── 7. Scatter Plot ───────────────────────────────────────────────────────
    with tabs[6]:
        st.subheader("Scatter Plot")
        c1, c2, c3 = st.columns(3)
        with c1:
            sc_x = st.selectbox("X-axis", num_cols, key="sc_x")
        with c2:
            sc_y = st.selectbox("Y-axis", num_cols,
                                index=min(1, len(num_cols) - 1), key="sc_y")
        with c3:
            sc_color = st.selectbox("Color by", ["None"] + cat_cols, key="sc_color")
        sc_size = st.selectbox("Bubble size", ["None"] + num_cols, key="sc_size")
        use_trendline = st.checkbox("Show OLS trendline", value=True, key="sc_trend")
        fig = px.scatter(
            df, x=sc_x, y=sc_y,
            color=None if sc_color == "None" else sc_color,
            size=None  if sc_size  == "None" else sc_size,
            trendline="ols" if use_trendline else None,
            title=f"{sc_x} vs {sc_y}",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(_apply_layout(fig, 460), use_container_width=True)

    # ── 8. Regional Analysis ──────────────────────────────────────────────────
    with tabs[7]:
        st.subheader("Regional Analysis")
        if not cat_cols or not num_cols:
            st.info("Need at least one categorical and one numeric column.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                reg_col_sel = st.selectbox(
                    "Region column", cat_cols,
                    index=cat_cols.index(region_col) if region_col in cat_cols else 0,
                    key="reg_col",
                )
            with c2:
                reg_val = st.selectbox(
                    "Metric", num_cols,
                    index=num_cols.index(sales_col) if sales_col in num_cols else 0,
                    key="reg_val",
                )
            with c3:
                reg_agg = st.selectbox("Aggregation", ["sum", "mean"], key="reg_agg")

            grp = df.groupby(reg_col_sel)[reg_val].agg(reg_agg).reset_index()
            grp.columns = [reg_col_sel, "value"]

            col_l, col_r = st.columns(2)
            with col_l:
                fig_bar = px.bar(
                    grp.sort_values("value", ascending=False),
                    x=reg_col_sel, y="value",
                    color="value",
                    color_continuous_scale="Blues",
                    text=grp.sort_values("value", ascending=False)["value"].apply(
                        lambda v: f"${v:,.0f}"
                    ),
                    title=f"{reg_agg.capitalize()} {reg_val} by {reg_col_sel}",
                )
                fig_bar.update_traces(textposition="outside")
                fig_bar.update_layout(
                    height=380, coloraxis_showscale=False, xaxis_tickangle=-20,
                    margin=dict(t=48, b=48, l=8, r=8),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_bar, use_container_width=True)

            with col_r:
                fig_pie = px.pie(
                    grp, names=reg_col_sel, values="value",
                    title=f"{reg_col_sel} Share of {reg_val}",
                    hole=0.40,
                    color_discrete_sequence=px.colors.qualitative.Bold,
                )
                fig_pie.update_traces(textinfo="percent+label")
                fig_pie.update_layout(height=380, margin=dict(t=48, b=10),
                                       paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_pie, use_container_width=True)

            # Data table
            with st.expander("View regional data table"):
                st.dataframe(
                    grp.sort_values("value", ascending=False),
                    use_container_width=True,
                    hide_index=True,
                )

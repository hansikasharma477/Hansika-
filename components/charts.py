"""
Visualization dashboard — five required charts plus four bonus chart types,
all driven by the uploaded dataset.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.analytics import infer_date_column, _guess_col


def _layout(fig, height: int = 420):
    fig.update_layout(
        height=height,
        margin=dict(t=52, b=36, l=10, r=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Helvetica, Arial, sans-serif"),
    )
    return fig


def render_charts(df: pd.DataFrame) -> None:
    """Render the full chart dashboard in labelled tabs."""

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols     = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not numeric_cols:
        st.warning("No numeric columns available for visualization.")
        return

    # Smart defaults
    sales_col  = _guess_col(numeric_cols, ["sales", "revenue", "amount"]) or numeric_cols[0]
    profit_col = _guess_col(numeric_cols, ["profit", "margin"])
    prod_col   = _guess_col(cat_cols, ["product", "item", "name"])
    cat_col    = _guess_col(cat_cols, ["category", "segment", "type"])
    date_col   = infer_date_column(df)

    tabs = st.tabs([
        "📈 Sales Trend",
        "📊 Product Sales",
        "🥧 Category Pie",
        "📅 Monthly Revenue",
        "🔥 Correlation",
        "📉 Histogram",
        "⚡ Scatter",
        "🗺 Region Heatmap",
    ])

    # ── 1. Sales Trend Line Chart ──────────────────────────────────────────────
    with tabs[0]:
        st.subheader("Sales Trend Over Time")
        if date_col is None:
            st.info("No date column detected. Upload a dataset with a Date/Time column.")
        else:
            temp = df.copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            temp = temp.dropna(subset=[date_col])

            c1, c2 = st.columns(2)
            with c1:
                trend_cols = st.multiselect(
                    "Metrics", numeric_cols,
                    default=[sales_col] + ([profit_col] if profit_col else []),
                    key="trend_cols",
                )
            with c2:
                freq = st.selectbox("Period", ["Monthly", "Weekly", "Daily"], key="trend_freq")

            freq_map = {"Monthly": "ME", "Weekly": "W", "Daily": "D"}
            rule = freq_map[freq]

            if trend_cols:
                grp = temp.resample(rule, on=date_col)[trend_cols].sum().reset_index()
                fig = px.line(
                    grp, x=date_col, y=trend_cols,
                    title=f"{freq} Sales Trend",
                    markers=True,
                    color_discrete_sequence=px.colors.qualitative.Bold,
                )
                fig.update_traces(line_width=2.5)
                st.plotly_chart(_layout(fig), use_container_width=True)

    # ── 2. Product Wise Sales Bar Chart ───────────────────────────────────────
    with tabs[1]:
        st.subheader("Product Wise Sales")
        if not prod_col:
            prod_col_sel = st.selectbox("Select product/category column", cat_cols, key="prod_bar")
        else:
            prod_col_sel = st.selectbox("Column", cat_cols,
                                        index=cat_cols.index(prod_col) if prod_col in cat_cols else 0,
                                        key="prod_bar")

        c1, c2, c3 = st.columns(3)
        with c1:
            val_col = st.selectbox("Value", numeric_cols,
                                   index=numeric_cols.index(sales_col) if sales_col in numeric_cols else 0,
                                   key="prod_val")
        with c2:
            agg = st.selectbox("Aggregation", ["sum", "mean", "count"], key="prod_agg")
        with c3:
            top_n = st.slider("Top N", 5, 25, 12, key="prod_topn")

        grouped = df.groupby(prod_col_sel)[val_col].agg(agg).nlargest(top_n).reset_index()
        grouped.columns = [prod_col_sel, "value"]

        fig = px.bar(
            grouped, x=prod_col_sel, y="value",
            color="value",
            color_continuous_scale=["#2E86AB", "#1E3A5F"],
            text=grouped["value"].apply(lambda v: f"${v:,.0f}" if agg in ("sum","mean") else f"{v:,}"),
            title=f"Top {top_n} {prod_col_sel} — {agg.capitalize()} of {val_col}",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            xaxis_tickangle=-30, coloraxis_showscale=False,
            height=440, margin=dict(t=52, b=70, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── 3. Category Pie Chart ─────────────────────────────────────────────────
    with tabs[2]:
        st.subheader("Category Distribution")
        c1, c2 = st.columns(2)
        with c1:
            pie_cat = st.selectbox(
                "Category", cat_cols,
                index=cat_cols.index(cat_col) if cat_col in cat_cols else 0,
                key="pie_cat",
            )
        with c2:
            pie_val = st.selectbox("Value", ["Count"] + numeric_cols, key="pie_val")
        max_slices = st.slider("Max slices", 3, 15, 8, key="pie_slices")

        if pie_val == "Count":
            pie_df = df[pie_cat].value_counts().head(max_slices).reset_index()
            pie_df.columns = [pie_cat, "Count"]
            vcol = "Count"
        else:
            pie_df = df.groupby(pie_cat)[pie_val].sum().nlargest(max_slices).reset_index()
            vcol = pie_val

        fig = px.pie(
            pie_df, names=pie_cat, values=vcol,
            title=f"{pie_cat} — {pie_val} Distribution",
            hole=0.38,
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(_layout(fig, 440), use_container_width=True)

    # ── 4. Monthly Revenue Chart ──────────────────────────────────────────────
    with tabs[3]:
        st.subheader("Monthly Revenue")
        if date_col is None:
            st.info("No date column detected.")
        else:
            temp = df.copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            temp = temp.dropna(subset=[date_col])

            rev_col = st.selectbox(
                "Revenue column", numeric_cols,
                index=numeric_cols.index(sales_col) if sales_col in numeric_cols else 0,
                key="monthly_rev",
            )
            color_by = st.selectbox("Color by (optional)", ["None"] + cat_cols, key="monthly_color")

            if color_by == "None":
                monthly = temp.resample("ME", on=date_col)[rev_col].sum().reset_index()
                monthly.columns = [date_col, rev_col]
                monthly["Month"] = monthly[date_col].dt.strftime("%b %Y")

                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=monthly["Month"], y=monthly[rev_col],
                    marker_color=["#1E3A5F" if v >= monthly[rev_col].median() else "#2E86AB"
                                  for v in monthly[rev_col]],
                    text=[f"${v:,.0f}" for v in monthly[rev_col]],
                    textposition="outside",
                    name=rev_col,
                ))
                fig.add_trace(go.Scatter(
                    x=monthly["Month"], y=monthly[rev_col],
                    mode="lines+markers", line=dict(color="#FD7E14", width=2),
                    name="Trend",
                ))
            else:
                temp["_month"] = temp[date_col].dt.to_period("M").astype(str)
                monthly = temp.groupby(["_month", color_by])[rev_col].sum().reset_index()
                monthly.columns = ["Month", color_by, rev_col]
                fig = px.bar(monthly, x="Month", y=rev_col, color=color_by,
                             barmode="stack", title=f"Monthly {rev_col} by {color_by}",
                             color_discrete_sequence=px.colors.qualitative.Bold)

            fig.update_layout(
                title=f"Monthly {rev_col}",
                height=440, margin=dict(t=52, b=60, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                xaxis_tickangle=-30,
            )
            st.plotly_chart(fig, use_container_width=True)

    # ── 5. Correlation Heatmap ────────────────────────────────────────────────
    with tabs[4]:
        st.subheader("Correlation Heatmap")
        if len(numeric_cols) < 2:
            st.info("Need at least 2 numeric columns.")
        else:
            sel = st.multiselect(
                "Select columns",
                options=numeric_cols,
                default=numeric_cols[:min(8, len(numeric_cols))],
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
                    height=max(380, len(sel) * 55),
                    margin=dict(t=52, b=20, l=10, r=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, use_container_width=True)

                # Insights
                mask = ~np.eye(len(corr), dtype=bool)
                pairs = (corr.where(mask).abs()
                             .unstack()
                             .dropna()
                             .sort_values(ascending=False))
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
        st.subheader("Distribution Histogram")
        c1, c2, c3 = st.columns(3)
        with c1:
            hist_col = st.selectbox("Column", numeric_cols, key="hist_col")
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
        st.plotly_chart(_layout(fig), use_container_width=True)

    # ── 7. Scatter Plot ───────────────────────────────────────────────────────
    with tabs[6]:
        st.subheader("Scatter Plot")
        c1, c2, c3 = st.columns(3)
        with c1:
            sc_x = st.selectbox("X-axis", numeric_cols, key="sc_x")
        with c2:
            sc_y = st.selectbox("Y-axis", numeric_cols,
                                index=min(1, len(numeric_cols) - 1), key="sc_y")
        with c3:
            sc_col = st.selectbox("Color by", ["None"] + cat_cols, key="sc_col")
        sc_size = st.selectbox("Bubble size", ["None"] + numeric_cols, key="sc_size")
        fig = px.scatter(
            df, x=sc_x, y=sc_y,
            color=None if sc_col == "None" else sc_col,
            size=None if sc_size == "None" else sc_size,
            trendline="ols",
            title=f"{sc_x} vs {sc_y}",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(_layout(fig, 450), use_container_width=True)

    # ── 8. Region / Category Heatmap ─────────────────────────────────────────
    with tabs[7]:
        st.subheader("Aggregation Heatmap")
        if len(cat_cols) < 2 or not numeric_cols:
            st.info("Need at least 2 categorical and 1 numeric column.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                h_row = st.selectbox("Rows", cat_cols, key="heat_row")
            with c2:
                h_col = st.selectbox(
                    "Columns", [c for c in cat_cols if c != h_row], key="heat_col"
                )
            with c3:
                h_val = st.selectbox("Values", numeric_cols, key="heat_val")
            pivot = df.pivot_table(values=h_val, index=h_row, columns=h_col,
                                   aggfunc="sum", fill_value=0)
            fig = px.imshow(
                pivot,
                color_continuous_scale="Blues",
                title=f"Total {h_val} — {h_row} × {h_col}",
                aspect="auto",
            )
            fig.update_layout(
                height=max(340, len(pivot) * 38),
                margin=dict(t=52, b=20, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)

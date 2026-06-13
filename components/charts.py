"""
Visualization component — renders bar, line, pie, histogram,
scatter, heatmap, and correlation matrix charts via Plotly.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.figure_factory as ff
import plotly.graph_objects as go
from utils.analytics import infer_date_column


def render_charts(df: pd.DataFrame) -> None:
    """Render the full chart dashboard."""

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not numeric_cols:
        st.warning("No numeric columns available for visualization.")
        return

    tab_bar, tab_line, tab_pie, tab_hist, tab_scatter, tab_heat, tab_corr = st.tabs(
        ["Bar Chart", "Line Chart", "Pie Chart", "Histogram", "Scatter Plot", "Heatmap", "Correlation Matrix"]
    )

    # -----------------------------------------------------------------------
    # Bar Chart
    # -----------------------------------------------------------------------
    with tab_bar:
        st.subheader("Bar Chart")
        if not cat_cols:
            st.info("A categorical column is required for bar charts.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                x_col = st.selectbox("X-axis (Category)", cat_cols, key="bar_x")
            with c2:
                y_col = st.selectbox("Y-axis (Numeric)", numeric_cols, key="bar_y")
            with c3:
                agg = st.selectbox("Aggregation", ["sum", "mean", "count", "max", "min"], key="bar_agg")

            color_col = st.selectbox("Color by (optional)", ["None"] + cat_cols, key="bar_color")
            color_col = None if color_col == "None" else color_col

            grouped = df.groupby(x_col)[y_col].agg(agg).reset_index()
            grouped.columns = [x_col, f"{agg}_{y_col}"]
            grouped = grouped.sort_values(f"{agg}_{y_col}", ascending=False)

            fig = px.bar(
                grouped,
                x=x_col,
                y=f"{agg}_{y_col}",
                color=x_col if color_col is None else color_col,
                title=f"{agg.capitalize()} of {y_col} by {x_col}",
                text=grouped[f"{agg}_{y_col}"].apply(lambda v: f"{v:,.1f}"),
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(height=420, showlegend=False, margin=dict(t=50, b=40))
            st.plotly_chart(fig, use_container_width=True)

    # -----------------------------------------------------------------------
    # Line Chart
    # -----------------------------------------------------------------------
    with tab_line:
        st.subheader("Line Chart")
        date_col = infer_date_column(df)
        all_x_options = ([date_col] if date_col else []) + cat_cols + numeric_cols

        c1, c2 = st.columns(2)
        with c1:
            x_col = st.selectbox("X-axis", all_x_options, key="line_x")
        with c2:
            y_cols = st.multiselect("Y-axis (one or more)", numeric_cols, default=numeric_cols[:1], key="line_y")

        if not y_cols:
            st.info("Select at least one Y-axis column.")
        else:
            line_data = df.copy()
            if date_col and x_col == date_col:
                line_data[x_col] = pd.to_datetime(line_data[x_col], errors="coerce")
                line_data = line_data.dropna(subset=[x_col]).sort_values(x_col)

            fig = px.line(
                line_data,
                x=x_col,
                y=y_cols,
                title=f"Trend of {', '.join(y_cols)} over {x_col}",
                markers=True,
            )
            fig.update_layout(height=420, margin=dict(t=50, b=40))
            st.plotly_chart(fig, use_container_width=True)

    # -----------------------------------------------------------------------
    # Pie Chart
    # -----------------------------------------------------------------------
    with tab_pie:
        st.subheader("Pie Chart")
        if not cat_cols:
            st.info("A categorical column is required for pie charts.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                pie_cat = st.selectbox("Category", cat_cols, key="pie_cat")
            with c2:
                pie_val = st.selectbox("Value (optional)", ["Count"] + numeric_cols, key="pie_val")

            max_slices = st.slider("Max slices", 3, 20, 8, key="pie_slices")

            if pie_val == "Count":
                pie_df = df[pie_cat].value_counts().head(max_slices).reset_index()
                pie_df.columns = [pie_cat, "Count"]
                val_col = "Count"
            else:
                pie_df = df.groupby(pie_cat)[pie_val].sum().nlargest(max_slices).reset_index()
                val_col = pie_val

            fig = px.pie(
                pie_df,
                names=pie_cat,
                values=val_col,
                title=f"Distribution of {pie_cat}",
                hole=0.35,
            )
            fig.update_traces(textposition="inside", textinfo="percent+label")
            fig.update_layout(height=420, margin=dict(t=50))
            st.plotly_chart(fig, use_container_width=True)

    # -----------------------------------------------------------------------
    # Histogram
    # -----------------------------------------------------------------------
    with tab_hist:
        st.subheader("Histogram")
        c1, c2, c3 = st.columns(3)
        with c1:
            hist_col = st.selectbox("Column", numeric_cols, key="hist_col")
        with c2:
            bins = st.slider("Bins", 5, 100, 30, key="hist_bins")
        with c3:
            hist_color = st.selectbox("Color by", ["None"] + cat_cols, key="hist_color")

        fig = px.histogram(
            df,
            x=hist_col,
            nbins=bins,
            color=None if hist_color == "None" else hist_color,
            marginal="box",
            title=f"Distribution of {hist_col}",
        )
        fig.update_layout(height=420, margin=dict(t=50, b=40))
        st.plotly_chart(fig, use_container_width=True)

    # -----------------------------------------------------------------------
    # Scatter Plot
    # -----------------------------------------------------------------------
    with tab_scatter:
        st.subheader("Scatter Plot")
        c1, c2, c3 = st.columns(3)
        with c1:
            sc_x = st.selectbox("X-axis", numeric_cols, key="sc_x")
        with c2:
            sc_y = st.selectbox("Y-axis", numeric_cols, index=min(1, len(numeric_cols) - 1), key="sc_y")
        with c3:
            sc_color = st.selectbox("Color by", ["None"] + cat_cols, key="sc_color")

        sc_size = st.selectbox("Size by (optional)", ["None"] + numeric_cols, key="sc_size")

        fig = px.scatter(
            df,
            x=sc_x,
            y=sc_y,
            color=None if sc_color == "None" else sc_color,
            size=None if sc_size == "None" else sc_size,
            trendline="ols",
            title=f"{sc_x} vs {sc_y}",
            hover_data=df.columns.tolist()[:6],
        )
        fig.update_layout(height=450, margin=dict(t=50, b=40))
        st.plotly_chart(fig, use_container_width=True)

    # -----------------------------------------------------------------------
    # Heatmap (numeric aggregation)
    # -----------------------------------------------------------------------
    with tab_heat:
        st.subheader("Aggregation Heatmap")
        if len(cat_cols) < 2 or not numeric_cols:
            st.info("At least 2 categorical columns and 1 numeric column are required.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                h_row = st.selectbox("Rows", cat_cols, key="heat_row")
            with c2:
                h_col_sel = st.selectbox("Columns", [c for c in cat_cols if c != h_row], key="heat_col")
            with c3:
                h_val = st.selectbox("Values", numeric_cols, key="heat_val")

            pivot = df.pivot_table(values=h_val, index=h_row, columns=h_col_sel, aggfunc="sum", fill_value=0)
            fig = px.imshow(
                pivot,
                color_continuous_scale="Blues",
                title=f"Total {h_val} by {h_row} × {h_col_sel}",
                aspect="auto",
            )
            fig.update_layout(height=max(350, len(pivot) * 40), margin=dict(t=50))
            st.plotly_chart(fig, use_container_width=True)

    # -----------------------------------------------------------------------
    # Correlation Matrix
    # -----------------------------------------------------------------------
    with tab_corr:
        st.subheader("Correlation Matrix")
        if len(numeric_cols) < 2:
            st.info("At least 2 numeric columns are required.")
        else:
            selected_corr_cols = st.multiselect(
                "Select columns",
                options=numeric_cols,
                default=numeric_cols[:min(8, len(numeric_cols))],
                key="corr_cols",
            )
            if len(selected_corr_cols) < 2:
                st.info("Select at least 2 columns.")
            else:
                corr = df[selected_corr_cols].corr().round(3)
                fig = px.imshow(
                    corr,
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    text_auto=True,
                    title="Pearson Correlation Matrix",
                    aspect="auto",
                )
                fig.update_layout(height=max(400, len(selected_corr_cols) * 60), margin=dict(t=50))
                st.plotly_chart(fig, use_container_width=True)

                # Highlight strongest pairs
                corr_unstacked = corr.where(~np.eye(len(corr), dtype=bool)).abs().unstack().dropna()
                if not corr_unstacked.empty:
                    top_pairs = corr_unstacked.sort_values(ascending=False).head(3)
                    insights = []
                    for (c1_n, c2_n), val in top_pairs.items():
                        direction = "positive" if corr.loc[c1_n, c2_n] > 0 else "negative"
                        insights.append(f"**{c1_n}** ↔ **{c2_n}**: {direction} correlation of {val:.3f}")
                    st.info("Strongest correlations:\n\n" + "\n\n".join(insights))

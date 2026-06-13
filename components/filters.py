"""
Sidebar filter panel — dynamic category multi-select and numeric range sliders.
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, Any
from utils.data_processor import apply_filters


def render_filters(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    st.sidebar.markdown("---")
    st.sidebar.subheader("🎛 Data Filters")

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols     = df.select_dtypes(include=["object", "category"]).columns.tolist()

    filters: Dict[str, Any] = {}

    # ── Categorical filters ───────────────────────────────────────────────────
    if cat_cols:
        with st.sidebar.expander("Category Filters", expanded=False):
            cols_to_filter = st.multiselect(
                "Columns", cat_cols, default=[], key="cat_filter_cols"
            )
            for col in cols_to_filter:
                opts = sorted(df[col].dropna().unique().tolist())
                sel  = st.multiselect(col, opts, default=opts, key=f"cat_{col}")
                filters[col] = sel

    # ── Numeric filters ───────────────────────────────────────────────────────
    if numeric_cols:
        with st.sidebar.expander("Numeric Filters", expanded=False):
            cols_to_range = st.multiselect(
                "Columns", numeric_cols, default=[], key="num_filter_cols"
            )
            for col in cols_to_range:
                cmin, cmax = float(df[col].min()), float(df[col].max())
                if cmin == cmax:
                    st.sidebar.write(f"{col}: {cmin}")
                    continue
                lo, hi = st.slider(col, cmin, cmax, (cmin, cmax), key=f"num_{col}")
                filters[col] = (lo, hi)

    filtered = apply_filters(df, filters)

    if filters:
        st.sidebar.markdown("---")
        st.sidebar.metric(
            "Rows after filter", f"{len(filtered):,}",
            delta=f"{len(filtered) - len(df):,}", delta_color="normal",
        )

    return filtered

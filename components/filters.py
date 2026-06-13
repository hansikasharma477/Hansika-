"""
Interactive sidebar filter component.
Builds dynamic filters based on the DataFrame's column types
and returns the filtered DataFrame.
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, Any


def render_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Render sidebar filters and return the filtered DataFrame.
    """
    st.sidebar.header("Data Filters")

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if not numeric_cols and not cat_cols:
        st.sidebar.info("No filterable columns detected.")
        return df

    filters: Dict[str, Any] = {}

    # ----- Categorical multi-select filters ------------------------------------
    if cat_cols:
        st.sidebar.subheader("Category Filters")
        cols_to_filter = st.sidebar.multiselect(
            "Select columns to filter",
            options=cat_cols,
            default=[],
            key="cat_filter_select",
        )
        for col in cols_to_filter:
            options = sorted(df[col].dropna().unique().tolist())
            selected = st.sidebar.multiselect(
                f"{col}",
                options=options,
                default=options,
                key=f"cat_{col}",
            )
            filters[col] = selected

    # ----- Numeric range sliders -----------------------------------------------
    if numeric_cols:
        st.sidebar.subheader("Numeric Range Filters")
        cols_to_range = st.sidebar.multiselect(
            "Select numeric columns",
            options=numeric_cols,
            default=[],
            key="num_filter_select",
        )
        for col in cols_to_range:
            col_min = float(df[col].min())
            col_max = float(df[col].max())
            if col_min == col_max:
                st.sidebar.write(f"{col}: constant value {col_min}")
                continue
            lo, hi = st.sidebar.slider(
                f"{col}",
                min_value=col_min,
                max_value=col_max,
                value=(col_min, col_max),
                key=f"num_{col}",
            )
            filters[col] = (lo, hi)

    # ----- Apply filters -------------------------------------------------------
    from utils.data_processor import apply_filters
    filtered = apply_filters(df, filters)

    # Feedback
    original_rows = len(df)
    filtered_rows = len(filtered)
    if filters:
        st.sidebar.markdown("---")
        st.sidebar.metric(
            "Rows after filter",
            f"{filtered_rows:,}",
            delta=f"{filtered_rows - original_rows:,}",
            delta_color="normal",
        )

    return filtered

"""
File upload and initial data-preview component.
"""

import streamlit as st
import pandas as pd


def render_uploader() -> pd.DataFrame:
    """
    Render the file upload widget and return the loaded DataFrame.
    Returns an empty DataFrame if no file has been uploaded yet.
    """
    from utils.data_processor import load_dataset, clean_dataframe

    st.subheader("Upload Your Dataset")
    st.write(
        "Supported formats: **CSV**, **Excel (.xlsx / .xls)**. "
        "Maximum recommended size: 200 MB."
    )

    col_upload, col_sample = st.columns([3, 1])

    with col_upload:
        uploaded_file = st.file_uploader(
            label="Choose a file",
            type=["csv", "xlsx", "xls"],
            label_visibility="collapsed",
        )

    with col_sample:
        st.write("")
        use_sample = st.button("Load Sample Dataset", use_container_width=True)

    df = pd.DataFrame()

    if use_sample:
        try:
            df = pd.read_csv("sample_data/sample_dataset.csv")
            st.success("Sample dataset loaded successfully.")
            st.session_state["loaded_filename"] = "sample_dataset.csv"
        except Exception as e:
            st.error(f"Could not load sample data: {e}")

    elif uploaded_file is not None:
        with st.spinner("Reading file…"):
            df, error = load_dataset(uploaded_file)

        if error:
            st.error(error)
            return pd.DataFrame()

        df, changes = clean_dataframe(df)
        st.success(f"File loaded — {df.shape[0]:,} rows × {df.shape[1]} columns.")
        st.session_state["loaded_filename"] = uploaded_file.name

        if changes:
            cleaned_msgs = []
            if changes.get("empty_rows_removed"):
                cleaned_msgs.append(f"{changes['empty_rows_removed']} empty row(s) removed")
            date_parses = [k for k in changes if k.startswith("parsed_as_date_")]
            if date_parses:
                cols = [k.replace("parsed_as_date_", "") for k in date_parses]
                cleaned_msgs.append(f"Date parsing applied to: {', '.join(cols)}")
            if cleaned_msgs:
                st.info("Auto-clean applied: " + " | ".join(cleaned_msgs))

    return df


def render_data_preview(df: pd.DataFrame) -> None:
    """Display a quick preview of the DataFrame with row/column metadata."""
    if df.empty:
        return

    st.subheader("Data Preview")
    n_rows = st.slider("Rows to display", min_value=5, max_value=min(100, len(df)), value=10, step=5)
    st.dataframe(df.head(n_rows), use_container_width=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Rows", f"{df.shape[0]:,}")
    c2.metric("Total Columns", df.shape[1])
    c3.metric("Numeric Cols", len(df.select_dtypes(include="number").columns))
    c4.metric("Categorical Cols", len(df.select_dtypes(include=["object", "category"]).columns))

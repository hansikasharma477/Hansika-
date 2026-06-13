"""
File upload / sample dataset loader.
"""

import streamlit as st
import pandas as pd


def render_uploader() -> pd.DataFrame:
    from utils.data_processor import load_dataset, clean_dataframe

    st.subheader("Upload Your Dataset")
    st.write(
        "Supported formats: **CSV**, **Excel (.xlsx / .xls)**.  "
        "Or click **Load Sample Dataset** for an instant demo."
    )

    col_up, col_sample = st.columns([3, 1])
    with col_up:
        uploaded_file = st.file_uploader(
            "Choose a file", type=["csv", "xlsx", "xls"],
            label_visibility="collapsed",
        )
    with col_sample:
        st.write("")
        use_sample = st.button("📂 Load Sample Dataset", use_container_width=True, type="primary")

    df = pd.DataFrame()

    if use_sample:
        try:
            df = pd.read_csv("sample_data/sample_dataset.csv")
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
            st.success(
                f"✅ Sample dataset loaded — {df.shape[0]:,} rows × {df.shape[1]} columns. "
                "Navigate using the sidebar."
            )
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
        st.success(f"✅ File loaded — {df.shape[0]:,} rows × {df.shape[1]} columns.")
        st.session_state["loaded_filename"] = uploaded_file.name
        if changes:
            msgs = []
            if changes.get("empty_rows_removed"):
                msgs.append(f"{changes['empty_rows_removed']} empty row(s) removed")
            date_cols = [k.replace("parsed_as_date_", "") for k in changes if k.startswith("parsed_as_date_")]
            if date_cols:
                msgs.append(f"Date parsing applied to: {', '.join(date_cols)}")
            if msgs:
                st.info("Auto-clean: " + " | ".join(msgs))

    return df

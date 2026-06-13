"""
Data processing utilities for loading, cleaning and transforming datasets.
"""

import pandas as pd
import numpy as np
import io
from typing import Tuple, Dict, Any


def load_dataset(uploaded_file) -> Tuple[pd.DataFrame, str]:
    """
    Load a CSV or Excel file into a pandas DataFrame.

    Args:
        uploaded_file: Streamlit UploadedFile object

    Returns:
        Tuple of (DataFrame, error_message). error_message is empty string on success.
    """
    try:
        filename = uploaded_file.name.lower()

        if filename.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
        else:
            return pd.DataFrame(), "Unsupported file format. Please upload a CSV or Excel file."

        if df.empty:
            return pd.DataFrame(), "The uploaded file appears to be empty."

        return df, ""

    except Exception as e:
        return pd.DataFrame(), f"Error reading file: {str(e)}"


def get_data_quality_report(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a comprehensive data quality report for a DataFrame.

    Args:
        df: Input DataFrame

    Returns:
        Dictionary with data quality metrics
    """
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = df.isnull().sum().sum()
    duplicate_rows = df.duplicated().sum()

    missing_by_column = df.isnull().sum()
    missing_by_column = missing_by_column[missing_by_column > 0]

    missing_pct_by_col = (df.isnull().sum() / len(df) * 100).round(2)

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    datetime_cols = df.select_dtypes(include=["datetime"]).columns.tolist()

    return {
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],
        "total_cells": total_cells,
        "missing_cells": int(missing_cells),
        "missing_pct": round(missing_cells / total_cells * 100, 2) if total_cells > 0 else 0,
        "duplicate_rows": int(duplicate_rows),
        "duplicate_pct": round(duplicate_rows / df.shape[0] * 100, 2) if df.shape[0] > 0 else 0,
        "missing_by_column": missing_by_column.to_dict(),
        "missing_pct_by_col": missing_pct_by_col.to_dict(),
        "numeric_cols": numeric_cols,
        "categorical_cols": categorical_cols,
        "datetime_cols": datetime_cols,
        "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 3),
    }


def clean_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """
    Perform standard cleaning operations on a DataFrame.

    Returns the cleaned DataFrame and a summary of changes made.
    """
    changes: Dict[str, int] = {}
    cleaned = df.copy()

    # Drop fully empty rows
    before = len(cleaned)
    cleaned.dropna(how="all", inplace=True)
    removed_empty = before - len(cleaned)
    if removed_empty > 0:
        changes["empty_rows_removed"] = removed_empty

    # Strip whitespace from string columns
    str_cols = cleaned.select_dtypes(include="object").columns
    for col in str_cols:
        cleaned[col] = cleaned[col].str.strip()

    # Attempt to parse date-like columns
    for col in cleaned.columns:
        if cleaned[col].dtype == object:
            try:
                parsed = pd.to_datetime(cleaned[col], infer_datetime_format=True, errors="coerce")
                if parsed.notna().sum() > len(cleaned) * 0.6:
                    cleaned[col] = parsed
                    changes[f"parsed_as_date_{col}"] = 1
            except Exception:
                pass

    return cleaned, changes


def get_descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return an enhanced descriptive statistics table for numeric columns.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.empty:
        return pd.DataFrame()

    stats = numeric_df.describe().T
    stats["median"] = numeric_df.median()
    stats["skewness"] = numeric_df.skew()
    stats["kurtosis"] = numeric_df.kurtosis()
    stats["missing"] = numeric_df.isnull().sum()
    stats["missing_%"] = (numeric_df.isnull().sum() / len(df) * 100).round(2)

    # Round for display
    stats = stats.round(3)
    return stats


def apply_filters(df: pd.DataFrame, filters: Dict[str, Any]) -> pd.DataFrame:
    """
    Apply a dictionary of column filters to a DataFrame.

    Supports:
      - Numeric range filters: {"column": (min_val, max_val)}
      - Categorical multi-select filters: {"column": [val1, val2, ...]}
    """
    filtered = df.copy()

    for column, condition in filters.items():
        if column not in filtered.columns:
            continue

        if isinstance(condition, (list, tuple)) and len(condition) == 2:
            lo, hi = condition
            # Range filter for numeric
            if filtered[column].dtype in [np.float64, np.int64, float, int]:
                filtered = filtered[
                    (filtered[column] >= lo) & (filtered[column] <= hi)
                ]
            else:
                # Treat as multi-select for non-numeric
                if lo:
                    filtered = filtered[filtered[column].isin(lo)]

        elif isinstance(condition, list):
            if condition:
                filtered = filtered[filtered[column].isin(condition)]

    return filtered


def convert_df_to_csv(df: pd.DataFrame) -> bytes:
    """Encode a DataFrame as UTF-8 CSV bytes for download."""
    return df.to_csv(index=False).encode("utf-8")

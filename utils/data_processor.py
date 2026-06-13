"""
Data processing utilities — loading, cleaning, transforming, and filtering datasets.
"""

import pandas as pd
import numpy as np
import io
from typing import Tuple, Dict, Any


def load_dataset(uploaded_file) -> Tuple[pd.DataFrame, str]:
    try:
        name = uploaded_file.name.lower()
        if name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
        else:
            return pd.DataFrame(), "Unsupported format. Please upload CSV or Excel."
        if df.empty:
            return pd.DataFrame(), "The uploaded file appears to be empty."
        return df, ""
    except Exception as e:
        return pd.DataFrame(), f"Error reading file: {str(e)}"


def get_data_quality_report(df: pd.DataFrame) -> Dict[str, Any]:
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    missing_by_col = df.isnull().sum()
    missing_by_col = missing_by_col[missing_by_col > 0]

    # Quality score  (0–100)
    # Penalise missing values and duplicates
    miss_penalty  = min(missing_cells / total_cells * 100, 50) if total_cells else 0
    dup_penalty   = min(duplicate_rows / len(df) * 100, 30) if len(df) else 0
    score = max(0, round(100 - miss_penalty - dup_penalty))

    return {
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],
        "total_cells": total_cells,
        "missing_cells": missing_cells,
        "missing_pct": round(missing_cells / total_cells * 100, 2) if total_cells else 0,
        "duplicate_rows": duplicate_rows,
        "duplicate_pct": round(duplicate_rows / df.shape[0] * 100, 2) if df.shape[0] else 0,
        "missing_by_column": missing_by_col.to_dict(),
        "missing_pct_by_col": (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
        "numeric_cols": df.select_dtypes(include=[np.number]).columns.tolist(),
        "categorical_cols": df.select_dtypes(include=["object", "category"]).columns.tolist(),
        "datetime_cols": df.select_dtypes(include=["datetime"]).columns.tolist(),
        "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 3),
        "quality_score": score,
    }


def clean_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    changes: Dict[str, int] = {}
    cleaned = df.copy()

    before = len(cleaned)
    cleaned.dropna(how="all", inplace=True)
    removed = before - len(cleaned)
    if removed:
        changes["empty_rows_removed"] = removed

    for col in cleaned.select_dtypes(include="object").columns:
        cleaned[col] = cleaned[col].str.strip()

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
    num_df = df.select_dtypes(include=[np.number])
    if num_df.empty:
        return pd.DataFrame()
    stats = num_df.describe().T
    stats["median"]   = num_df.median()
    stats["skewness"] = num_df.skew()
    stats["kurtosis"] = num_df.kurtosis()
    stats["missing"]  = num_df.isnull().sum()
    return stats.round(3)


def apply_filters(df: pd.DataFrame, filters: Dict[str, Any]) -> pd.DataFrame:
    filtered = df.copy()
    for column, condition in filters.items():
        if column not in filtered.columns:
            continue
        if isinstance(condition, (list, tuple)) and len(condition) == 2:
            lo, hi = condition
            if filtered[column].dtype in [np.float64, np.int64, float, int]:
                filtered = filtered[(filtered[column] >= lo) & (filtered[column] <= hi)]
            elif lo:
                filtered = filtered[filtered[column].isin(lo)]
        elif isinstance(condition, list) and condition:
            filtered = filtered[filtered[column].isin(condition)]
    return filtered


def convert_df_to_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")

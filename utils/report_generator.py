"""
Report generation utilities — builds a plain-text analytics summary
that users can download as a .txt file.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from utils.data_processor import get_data_quality_report, get_descriptive_stats
from utils.analytics import get_outlier_summary


def generate_report(df: pd.DataFrame, filename: str = "dataset") -> bytes:
    """
    Generate a comprehensive analytics report for the given DataFrame.

    Returns UTF-8 encoded bytes suitable for a Streamlit download button.
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    quality = get_data_quality_report(df)
    desc = get_descriptive_stats(df)
    outlier_df = get_outlier_summary(df)

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    lines = [
        "=" * 70,
        "              AI DATA ANALYST ASSISTANT — ANALYTICS REPORT",
        "=" * 70,
        f"  Generated On  : {now}",
        f"  Source File   : {filename}",
        "=" * 70,
        "",
        "1. DATASET OVERVIEW",
        "-" * 40,
        f"  Total Rows          : {quality['total_rows']:,}",
        f"  Total Columns       : {quality['total_columns']}",
        f"  Numeric Columns     : {len(quality['numeric_cols'])}",
        f"  Categorical Columns : {len(quality['categorical_cols'])}",
        f"  Memory Usage        : {quality['memory_usage_mb']} MB",
        "",
        "2. DATA QUALITY",
        "-" * 40,
        f"  Total Missing Values : {quality['missing_cells']:,} ({quality['missing_pct']}%)",
        f"  Duplicate Rows       : {quality['duplicate_rows']:,} ({quality['duplicate_pct']}%)",
    ]

    if quality["missing_by_column"]:
        lines.append("")
        lines.append("  Missing Values by Column:")
        for col, cnt in quality["missing_by_column"].items():
            pct = quality["missing_pct_by_col"].get(col, 0)
            lines.append(f"    - {col}: {cnt} ({pct}%)")
    else:
        lines.append("  No missing values detected.")

    lines += [
        "",
        "3. COLUMN LISTING",
        "-" * 40,
    ]
    for col in df.columns:
        dtype = str(df[col].dtype)
        uniq = df[col].nunique()
        miss = df[col].isnull().sum()
        lines.append(f"  {col:<30} dtype={dtype:<15} unique={uniq:<8} missing={miss}")

    if not desc.empty:
        lines += [
            "",
            "4. DESCRIPTIVE STATISTICS (Numeric Columns)",
            "-" * 40,
        ]
        lines.append(desc.to_string())

    if not outlier_df.empty:
        lines += [
            "",
            "5. OUTLIER ANALYSIS (IQR Method)",
            "-" * 40,
        ]
        lines.append(outlier_df.to_string(index=False))

    if cat_cols:
        lines += [
            "",
            "6. CATEGORICAL COLUMN DISTRIBUTIONS",
            "-" * 40,
        ]
        for col in cat_cols[:6]:
            vc = df[col].value_counts().head(10)
            lines.append(f"\n  {col}:")
            for val, cnt in vc.items():
                pct = round(cnt / len(df) * 100, 1)
                lines.append(f"    {str(val):<30} {cnt:>6} records  ({pct}%)")

    if numeric_cols:
        lines += [
            "",
            "7. KEY METRICS",
            "-" * 40,
        ]
        for col in numeric_cols[:8]:
            series = df[col].dropna()
            lines.append(
                f"  {col:<30} sum={series.sum():>14,.2f}  mean={series.mean():>12,.4f}"
                f"  min={series.min():>12,.4f}  max={series.max():>12,.4f}"
            )

    lines += [
        "",
        "=" * 70,
        "  END OF REPORT",
        "=" * 70,
    ]

    return "\n".join(lines).encode("utf-8")

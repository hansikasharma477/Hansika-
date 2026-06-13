"""
Analytical engine for pattern detection, outlier identification,
trend analysis, and natural-language question answering.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional


# ---------------------------------------------------------------------------
# Outlier detection
# ---------------------------------------------------------------------------

def detect_outliers_iqr(series: pd.Series) -> Dict[str, Any]:
    """
    Detect outliers in a numeric series using the IQR method.
    """
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    outliers = series[(series < lower) | (series > upper)]

    return {
        "count": len(outliers),
        "pct": round(len(outliers) / len(series) * 100, 2),
        "lower_bound": round(lower, 4),
        "upper_bound": round(upper, 4),
        "min_outlier": round(outliers.min(), 4) if len(outliers) > 0 else None,
        "max_outlier": round(outliers.max(), 4) if len(outliers) > 0 else None,
    }


def get_outlier_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute IQR-based outlier summary for all numeric columns.
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    rows = []
    for col in numeric_cols:
        info = detect_outliers_iqr(df[col].dropna())
        rows.append({
            "Column": col,
            "Outlier Count": info["count"],
            "Outlier %": f"{info['pct']}%",
            "Lower Bound": info["lower_bound"],
            "Upper Bound": info["upper_bound"],
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Top-N analysis
# ---------------------------------------------------------------------------

def top_n_by_column(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    n: int = 5,
    agg: str = "sum",
) -> pd.DataFrame:
    """
    Return the top-N rows when grouping group_col and aggregating value_col.
    """
    grouped = df.groupby(group_col)[value_col].agg(agg).reset_index()
    grouped.columns = [group_col, f"{agg}_{value_col}"]
    return grouped.nlargest(n, f"{agg}_{value_col}").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Trend helpers
# ---------------------------------------------------------------------------

def infer_date_column(df: pd.DataFrame) -> Optional[str]:
    """
    Return the name of the first datetime-like column found, or None.
    """
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
        if df[col].dtype == object:
            sample = df[col].dropna().head(20)
            try:
                parsed = pd.to_datetime(sample, infer_datetime_format=True, errors="coerce")
                if parsed.notna().sum() > len(sample) * 0.6:
                    return col
            except Exception:
                pass
    return None


# ---------------------------------------------------------------------------
# Natural-language Q&A engine
# ---------------------------------------------------------------------------

def answer_question(question: str, df: pd.DataFrame) -> str:
    """
    Generate an analytical response to a natural-language question
    based on the DataFrame provided.
    """
    if df.empty:
        return "No dataset loaded. Please upload a file first."

    q = question.lower().strip()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    # -----------------------------------------------------------------------
    # Dataset overview
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["how many rows", "how many records", "total records", "row count", "dataset size"]):
        return (
            f"The dataset contains **{df.shape[0]:,} rows** and **{df.shape[1]} columns**. "
            f"Numeric columns: {len(numeric_cols)}  |  Categorical columns: {len(cat_cols)}."
        )

    # -----------------------------------------------------------------------
    # Columns list
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["what columns", "list columns", "column names", "show columns"]):
        col_list = ", ".join(f"`{c}`" for c in df.columns)
        return f"The dataset has {df.shape[1]} columns: {col_list}."

    # -----------------------------------------------------------------------
    # Missing values
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["missing", "null", "nan", "empty"]):
        total_missing = df.isnull().sum().sum()
        if total_missing == 0:
            return "Great news — the dataset has **no missing values**."
        missing_detail = df.isnull().sum()
        missing_detail = missing_detail[missing_detail > 0].sort_values(ascending=False)
        lines = [f"- **{col}**: {cnt} missing ({cnt/len(df)*100:.1f}%)" for col, cnt in missing_detail.items()]
        return (
            f"The dataset has **{total_missing:,} missing values** across "
            f"{len(missing_detail)} column(s):\n\n" + "\n".join(lines)
        )

    # -----------------------------------------------------------------------
    # Duplicates
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["duplicate", "repeated"]):
        dup_count = df.duplicated().sum()
        pct = round(dup_count / len(df) * 100, 2)
        if dup_count == 0:
            return "There are **no duplicate rows** in the dataset."
        return f"There are **{dup_count:,} duplicate rows** ({pct}% of total records)."

    # -----------------------------------------------------------------------
    # Highest / best category
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["highest", "best", "top", "most", "maximum", "largest", "greatest"]):
        # Top N rows
        n = _extract_number(q) or 5
        if any(kw in q for kw in ["top", "best", "show"]) and n:
            return _format_top_n(df, q, n, numeric_cols, cat_cols)

        # Best category for a numeric column
        if cat_cols and numeric_cols:
            cat_col = _match_column(q, cat_cols) or cat_cols[0]
            num_col = _match_column(q, numeric_cols) or numeric_cols[0]
            best = df.groupby(cat_col)[num_col].sum().idxmax()
            val = df.groupby(cat_col)[num_col].sum().max()
            return (
                f"The **{cat_col}** with the highest total **{num_col}** is "
                f"**{best}** with a value of **{val:,.2f}**."
            )

    # -----------------------------------------------------------------------
    # Lowest / worst
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["lowest", "worst", "minimum", "smallest", "least"]):
        if cat_cols and numeric_cols:
            cat_col = _match_column(q, cat_cols) or cat_cols[0]
            num_col = _match_column(q, numeric_cols) or numeric_cols[0]
            worst = df.groupby(cat_col)[num_col].sum().idxmin()
            val = df.groupby(cat_col)[num_col].sum().min()
            return (
                f"The **{cat_col}** with the lowest total **{num_col}** is "
                f"**{worst}** with a value of **{val:,.2f}**."
            )

    # -----------------------------------------------------------------------
    # Outliers
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["outlier", "anomaly", "unusual", "extreme"]):
        target_col = _match_column(q, numeric_cols) if numeric_cols else None
        if target_col is None and numeric_cols:
            # Find the column with the most outliers
            most = max(numeric_cols, key=lambda c: detect_outliers_iqr(df[c].dropna())["count"])
            target_col = most

        if target_col:
            info = detect_outliers_iqr(df[target_col].dropna())
            if info["count"] == 0:
                return f"No outliers detected in **{target_col}** using the IQR method."
            return (
                f"**{target_col}** contains **{info['count']} outlier(s)** ({info['pct']}% of values). "
                f"Values outside the range **[{info['lower_bound']} — {info['upper_bound']}]** "
                f"are considered outliers. "
                f"Extreme values: min = {info['min_outlier']}, max = {info['max_outlier']}."
            )

    # -----------------------------------------------------------------------
    # Average / mean
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["average", "mean", "avg"]):
        target_col = _match_column(q, numeric_cols) if numeric_cols else None
        if target_col:
            avg = df[target_col].mean()
            return f"The average value of **{target_col}** is **{avg:,.4f}**."
        lines = [f"- **{c}**: {df[c].mean():,.4f}" for c in numeric_cols[:8]]
        return "Average values across numeric columns:\n\n" + "\n".join(lines)

    # -----------------------------------------------------------------------
    # Sum / total
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["sum", "total"]):
        target_col = _match_column(q, numeric_cols) if numeric_cols else None
        if target_col:
            total = df[target_col].sum()
            return f"The total sum of **{target_col}** is **{total:,.4f}**."

    # -----------------------------------------------------------------------
    # Correlation
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["correlat", "relationship", "related"]):
        if len(numeric_cols) < 2:
            return "Not enough numeric columns to compute correlations."
        corr = df[numeric_cols].corr()
        # Find strongest pair (excluding self-correlation)
        corr_unstacked = corr.where(~np.eye(len(corr), dtype=bool)).abs().unstack()
        if corr_unstacked.dropna().empty:
            return "Could not compute meaningful correlations."
        pair = corr_unstacked.idxmax()
        val = corr_unstacked.max()
        return (
            f"The strongest correlation is between **{pair[0]}** and **{pair[1]}** "
            f"with a coefficient of **{val:.4f}**. "
            f"Values close to 1 or -1 indicate a strong relationship."
        )

    # -----------------------------------------------------------------------
    # Trends
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["trend", "over time", "monthly", "growth"]):
        date_col = infer_date_column(df)
        if date_col is None:
            return (
                "No date column was detected in the dataset. "
                "Trend analysis requires a date or timestamp column."
            )
        if numeric_cols:
            target = _match_column(q, numeric_cols) or numeric_cols[0]
            temp = df.copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            monthly = temp.resample("ME", on=date_col)[target].sum()
            if len(monthly) >= 2:
                growth = ((monthly.iloc[-1] - monthly.iloc[0]) / monthly.iloc[0] * 100) if monthly.iloc[0] != 0 else 0
                direction = "increased" if growth > 0 else "decreased"
                return (
                    f"**{target}** has **{direction}** by {abs(growth):.1f}% "
                    f"from {monthly.index[0].strftime('%b %Y')} to {monthly.index[-1].strftime('%b %Y')}. "
                    f"First period: {monthly.iloc[0]:,.2f} → Last period: {monthly.iloc[-1]:,.2f}."
                )

    # -----------------------------------------------------------------------
    # Distribution / unique values
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["distribution", "unique", "how many categories", "distinct"]):
        target_col = _match_column(q, cat_cols) if cat_cols else None
        if target_col:
            vc = df[target_col].value_counts()
            lines = [f"- **{v}**: {c} records ({c/len(df)*100:.1f}%)" for v, c in vc.head(8).items()]
            return f"Distribution of **{target_col}** ({vc.nunique()} unique values):\n\n" + "\n".join(lines)

    # -----------------------------------------------------------------------
    # Summary / overview
    # -----------------------------------------------------------------------
    if any(kw in q for kw in ["summary", "overview", "describe", "tell me about"]):
        lines = [
            f"- **Rows**: {df.shape[0]:,}",
            f"- **Columns**: {df.shape[1]}",
            f"- **Numeric columns**: {', '.join(numeric_cols) if numeric_cols else 'None'}",
            f"- **Categorical columns**: {', '.join(cat_cols) if cat_cols else 'None'}",
            f"- **Missing values**: {df.isnull().sum().sum():,}",
            f"- **Duplicate rows**: {df.duplicated().sum():,}",
        ]
        if numeric_cols:
            lines.append(f"- **Total {numeric_cols[0]}**: {df[numeric_cols[0]].sum():,.2f}")
        return "**Dataset Summary:**\n\n" + "\n".join(lines)

    # -----------------------------------------------------------------------
    # Fallback
    # -----------------------------------------------------------------------
    suggestions = [
        "Which category has the highest revenue?",
        "Show top 5 products",
        "What trends are visible?",
        "Which column contains outliers?",
        "What is the average profit?",
        "Are there any missing values?",
        "What is the correlation between columns?",
        "Give me a summary of the dataset",
    ]
    sample = np.random.choice(suggestions, size=3, replace=False)
    return (
        "I couldn't match your question to a specific analysis. "
        "Try rephrasing — here are some examples:\n\n"
        + "\n".join(f"- *{s}*" for s in sample)
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _extract_number(text: str) -> Optional[int]:
    import re
    match = re.search(r"\b(\d+)\b", text)
    return int(match.group(1)) if match else None


def _match_column(query: str, columns: List[str]) -> Optional[str]:
    """Return the best matching column name found in the query string."""
    q_lower = query.lower()
    for col in columns:
        if col.lower() in q_lower:
            return col
    # Partial word match
    for col in columns:
        for word in col.lower().split("_"):
            if len(word) > 3 and word in q_lower:
                return col
    return None


def _format_top_n(df: pd.DataFrame, query: str, n: int, numeric_cols, cat_cols) -> str:
    if cat_cols and numeric_cols:
        cat_col = _match_column(query, cat_cols) or cat_cols[0]
        num_col = _match_column(query, numeric_cols) or numeric_cols[0]
        top = df.groupby(cat_col)[num_col].sum().nlargest(n).reset_index()
        lines = [
            f"{i+1}. **{row[cat_col]}** — {row[num_col]:,.2f}"
            for i, row in top.iterrows()
        ]
        return f"**Top {n} by {num_col}:**\n\n" + "\n".join(lines)
    top = df.head(n)
    return f"**Top {n} rows:**\n\n```\n{top.to_string(index=False)}\n```"

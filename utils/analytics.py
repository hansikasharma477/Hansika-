"""
Analytical engine — outlier detection, trend analysis,
and a natural-language Q&A engine tuned for the sample dataset schema.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional


# ---------------------------------------------------------------------------
# Outlier detection
# ---------------------------------------------------------------------------

def detect_outliers_iqr(series: pd.Series) -> Dict[str, Any]:
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outliers = series[(series < lower) | (series > upper)]
    return {
        "count": len(outliers),
        "pct": round(len(outliers) / len(series) * 100, 2) if len(series) else 0,
        "lower_bound": round(lower, 4),
        "upper_bound": round(upper, 4),
        "min_outlier": round(outliers.min(), 4) if len(outliers) else None,
        "max_outlier": round(outliers.max(), 4) if len(outliers) else None,
    }


def get_outlier_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in df.select_dtypes(include=[np.number]).columns:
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
# Top-N helper
# ---------------------------------------------------------------------------

def top_n_by_column(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    n: int = 5,
    agg: str = "sum",
) -> pd.DataFrame:
    grouped = df.groupby(group_col)[value_col].agg(agg).reset_index()
    grouped.columns = [group_col, f"{agg}_{value_col}"]
    return grouped.nlargest(n, f"{agg}_{value_col}").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Date column inference
# ---------------------------------------------------------------------------

def infer_date_column(df: pd.DataFrame) -> Optional[str]:
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
        if df[col].dtype == object:
            try:
                parsed = pd.to_datetime(df[col].dropna().head(20), infer_datetime_format=True, errors="coerce")
                if parsed.notna().sum() > 12:
                    return col
            except Exception:
                pass
    return None


# ---------------------------------------------------------------------------
# Natural-language Q&A engine
# ---------------------------------------------------------------------------

def answer_question(question: str, df: pd.DataFrame) -> str:
    if df.empty:
        return "No dataset loaded. Please upload a file first."

    q = question.lower().strip()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    # Helper: find best matching column name in query
    def match_col(cols):
        for c in cols:
            if c.lower() in q:
                return c
        for c in cols:
            for w in c.lower().replace("_", " ").split():
                if len(w) > 3 and w in q:
                    return c
        return None

    # ── highest revenue / sales product ──────────────────────────────────────
    if any(k in q for k in ["highest sales", "highest revenue", "most revenue",
                             "best selling product", "top product", "product.*highest",
                             "which product"]):
        prod_col = match_col(cat_cols) or _guess_col(cat_cols, ["product", "item", "name"])
        val_col  = match_col(numeric_cols) or _guess_col(numeric_cols, ["sales", "revenue", "amount"])
        if prod_col and val_col:
            top = df.groupby(prod_col)[val_col].sum().idxmax()
            val = df.groupby(prod_col)[val_col].sum().max()
            return (
                f"The product with the **highest {val_col}** is **{top}** "
                f"with a total of **${val:,.2f}**."
            )

    # ── best category ─────────────────────────────────────────────────────────
    if any(k in q for k in ["best category", "top category", "category.*best",
                             "category.*highest", "which category"]):
        cat_col = _guess_col(cat_cols, ["category", "segment", "type"])
        val_col = match_col(numeric_cols) or _guess_col(numeric_cols, ["sales", "revenue", "profit"])
        if cat_col and val_col:
            top = df.groupby(cat_col)[val_col].sum().idxmax()
            val = df.groupby(cat_col)[val_col].sum().max()
            pct = val / df[val_col].sum() * 100
            return (
                f"The best-performing category is **{top}** "
                f"with total **{val_col}** of **${val:,.2f}** "
                f"({pct:.1f}% of overall)."
            )

    # ── total revenue / sales ─────────────────────────────────────────────────
    if any(k in q for k in ["total revenue", "total sales", "overall revenue",
                             "overall sales", "sum of sales", "revenue total"]):
        val_col = _guess_col(numeric_cols, ["sales", "revenue", "amount"]) or (numeric_cols[0] if numeric_cols else None)
        if val_col:
            total = df[val_col].sum()
            avg   = df[val_col].mean()
            return (
                f"The **total {val_col}** across all records is **${total:,.2f}**. "
                f"Average per transaction: **${avg:,.2f}**."
            )

    # ── monthly trend ─────────────────────────────────────────────────────────
    if any(k in q for k in ["monthly trend", "month", "trend", "over time", "growth"]):
        date_col = infer_date_column(df)
        val_col  = _guess_col(numeric_cols, ["sales", "revenue", "profit"]) or (numeric_cols[0] if numeric_cols else None)
        if date_col and val_col:
            temp = df.copy()
            temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
            monthly = temp.resample("ME", on=date_col)[val_col].sum().dropna()
            if len(monthly) >= 2:
                best_month  = monthly.idxmax().strftime("%B %Y")
                worst_month = monthly.idxmin().strftime("%B %Y")
                growth = (monthly.iloc[-1] - monthly.iloc[0]) / monthly.iloc[0] * 100 if monthly.iloc[0] else 0
                direction = "increased" if growth > 0 else "decreased"
                return (
                    f"**Monthly {val_col} trend (last → first):** {direction} by **{abs(growth):.1f}%**.\n\n"
                    f"- Best month: **{best_month}** (${monthly.max():,.2f})\n"
                    f"- Worst month: **{worst_month}** (${monthly.min():,.2f})\n"
                    f"- Average monthly: **${monthly.mean():,.2f}**"
                )
        return "No date column was detected. Trend analysis requires a date/time column."

    # ── top 5 products ────────────────────────────────────────────────────────
    if any(k in q for k in ["top 5", "top five", "top 10", "top ten", "best products",
                             "top products", "show top"]):
        n = 10 if any(k in q for k in ["top 10", "top ten"]) else 5
        prod_col = _guess_col(cat_cols, ["product", "item", "name"]) or (cat_cols[0] if cat_cols else None)
        val_col  = _guess_col(numeric_cols, ["sales", "revenue", "profit"]) or (numeric_cols[0] if numeric_cols else None)
        if prod_col and val_col:
            top_df = df.groupby(prod_col)[val_col].sum().nlargest(n).reset_index()
            lines = [
                f"{i+1}. **{row[prod_col]}** — ${row[val_col]:,.2f}"
                for i, row in top_df.iterrows()
            ]
            return f"**Top {n} by {val_col}:**\n\n" + "\n".join(lines)

    # ── average ───────────────────────────────────────────────────────────────
    if any(k in q for k in ["average", "mean", "avg"]):
        target = match_col(numeric_cols)
        if target:
            return f"Average **{target}**: **{df[target].mean():,.4f}**"
        lines = [f"- **{c}**: {df[c].mean():,.4f}" for c in numeric_cols[:6]]
        return "Averages:\n\n" + "\n".join(lines)

    # ── missing values ────────────────────────────────────────────────────────
    if any(k in q for k in ["missing", "null", "nan", "empty"]):
        total = df.isnull().sum().sum()
        if total == 0:
            return "There are **no missing values** in the dataset."
        detail = df.isnull().sum()[df.isnull().sum() > 0].sort_values(ascending=False)
        lines = [f"- **{c}**: {v}" for c, v in detail.items()]
        return f"**{total:,} missing values** found:\n\n" + "\n".join(lines)

    # ── duplicates ────────────────────────────────────────────────────────────
    if any(k in q for k in ["duplicate", "repeated"]):
        dup = df.duplicated().sum()
        return (f"**{dup:,} duplicate rows** found ({dup/len(df)*100:.1f}%)."
                if dup else "No duplicate rows detected.")

    # ── outliers ──────────────────────────────────────────────────────────────
    if any(k in q for k in ["outlier", "anomaly", "unusual", "extreme"]):
        target = match_col(numeric_cols)
        if target is None and numeric_cols:
            target = max(numeric_cols, key=lambda c: detect_outliers_iqr(df[c].dropna())["count"])
        if target:
            info = detect_outliers_iqr(df[target].dropna())
            if info["count"] == 0:
                return f"No outliers in **{target}**."
            return (
                f"**{target}** has **{info['count']} outlier(s)** ({info['pct']}%). "
                f"Valid range: [{info['lower_bound']} — {info['upper_bound']}]. "
                f"Extreme values: min={info['min_outlier']}, max={info['max_outlier']}."
            )

    # ── dataset overview ──────────────────────────────────────────────────────
    if any(k in q for k in ["summary", "overview", "describe", "about", "how many rows",
                             "total records", "row count"]):
        val_col = _guess_col(numeric_cols, ["sales", "revenue"])
        lines = [
            f"- **Rows**: {df.shape[0]:,}",
            f"- **Columns**: {df.shape[1]}",
            f"- **Numeric**: {len(numeric_cols)} cols",
            f"- **Categorical**: {len(cat_cols)} cols",
            f"- **Missing values**: {df.isnull().sum().sum():,}",
            f"- **Duplicate rows**: {df.duplicated().sum():,}",
        ]
        if val_col:
            lines.append(f"- **Total {val_col}**: ${df[val_col].sum():,.2f}")
        return "**Dataset Overview:**\n\n" + "\n".join(lines)

    # ── correlation ───────────────────────────────────────────────────────────
    if any(k in q for k in ["correlat", "relationship"]):
        if len(numeric_cols) >= 2:
            corr = df[numeric_cols].corr().where(~np.eye(len(numeric_cols), dtype=bool)).abs()
            pair = corr.unstack().dropna().idxmax()
            val  = corr.unstack().dropna().max()
            direction = "positive" if df[numeric_cols].corr().loc[pair[0], pair[1]] > 0 else "negative"
            return (
                f"Strongest correlation: **{pair[0]}** ↔ **{pair[1]}** "
                f"({direction}, r = {val:.3f})."
            )

    # ── fallback ──────────────────────────────────────────────────────────────
    suggestions = [
        "Which product generated the highest sales?",
        "Which category performed best?",
        "What is the total revenue?",
        "Show the monthly trend",
        "Show top 5 products",
        "Are there any missing values?",
        "Which column contains outliers?",
        "Give me a summary of the dataset",
    ]
    sample = np.random.choice(suggestions, size=4, replace=False)
    return (
        "I couldn't find a direct match for your question. Try one of these:\n\n"
        + "\n".join(f"- *{s}*" for s in sample)
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _guess_col(cols: List[str], keywords: List[str]) -> Optional[str]:
    """Return the first column whose name contains any of the keywords."""
    for kw in keywords:
        for col in cols:
            if kw.lower() in col.lower():
                return col
    return None
